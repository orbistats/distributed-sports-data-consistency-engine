"""Read client for GET /api/customer/provider-data.

Contract read on 2026-12-31:
  https://docs.orbistats.com/api-reference/events.html
"""
from __future__ import annotations

import json
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

from ..errors import SourceError

PATH = "/api/customer/provider-data"


class _NoRedirect(HTTPRedirectHandler):
    """A redirect could carry the customer key to another host."""

    def redirect_request(self, *args, **kwargs):
        return None


class FeedClient:
    def __init__(self, base_url: str, customer_key: str, *,
                 source_name: str | None = None, timeout: float = 30.0,
                 opener: Callable[..., Any] | None = None):
        parsed = urlparse(base_url)
        local = parsed.hostname in ("localhost", "127.0.0.1")
        if parsed.scheme != "https" and not (parsed.scheme == "http" and local):
            raise ValueError("base_url must be https (http only for localhost)")
        if not customer_key:
            raise ValueError("customer_key is required")
        self.base_url, self._key = base_url.rstrip("/"), customer_key
        self.source_name, self.timeout = source_name, timeout
        self._open = opener or build_opener(_NoRedirect).open

    def __repr__(self) -> str:  # never include the key
        return f"FeedClient(base_url={self.base_url!r})"

    def get_page(self, since: int = 0, limit: int = 50) -> dict:
        if not 1 <= limit <= 1000:
            raise ValueError("limit must be between 1 and 1000")
        query: dict[str, Any] = {"since": since, "limit": limit}
        if self.source_name:
            query["sourceName"] = self.source_name
        request = Request(f"{self.base_url}{PATH}?{urlencode(query)}",
                          headers={"X-Customer-Key": self._key,
                                   "Accept": "application/json"})
        try:
            with self._open(request, timeout=self.timeout) as response:
                body = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            # 401/403 are documented and must not be retried unchanged.
            raise SourceError(f"HTTP {exc.code}",
                              retryable=exc.code in (408, 429, 500, 502, 503, 504)) from exc
        except (URLError, TimeoutError, ConnectionError, ValueError) as exc:
            raise SourceError(type(exc).__name__) from exc
        if not isinstance(body, dict) or body.get("ok") is False:
            raise SourceError("feed reported failure")
        return body
