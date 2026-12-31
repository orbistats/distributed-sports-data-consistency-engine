"""Client session guarantees: read-your-writes and monotonic reads."""
from __future__ import annotations

from .record import Version, canonical


class Session:
    """Remembers the highest version this client has written or seen."""

    def __init__(self, floor: dict[str, Version] | None = None):
        self._floor = dict(floor or {})

    def saw(self, key: str, version: Version) -> None:
        if key not in self._floor or version > self._floor[key]:
            self._floor[key] = version

    def required(self, key: str) -> Version | None:
        return self._floor.get(key)

    def token(self) -> str:
        """Portable form, e.g. to carry between HTTP requests."""
        return canonical({k: v.as_list() for k, v in self._floor.items()})

    @classmethod
    def from_token(cls, token: str) -> "Session":
        import json
        return cls({k: Version.from_list(v) for k, v in json.loads(token).items()})
