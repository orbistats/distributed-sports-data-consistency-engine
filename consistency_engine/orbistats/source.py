"""Map documented feed messages to engine records.

ASSUMPTIONS to confirm for your account:
  * each message is the full current state of (orbistatsId, dataType);
  * a larger message id is newer when two share the same lastUpdate second;
  * lastUpdate values use one consistent time zone.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Mapping

from ..errors import SourceError
from ..ingest import Page
from ..invariants import validate
from ..record import Record, canonical

DATE_FORMAT = "%d.%m.%Y, %H:%M:%S"  # documented day-first format
DATA_TYPES = ("Livescore", "InPlay", "PreMatch")


def to_record(message: Mapping[str, Any]) -> Record:
    data = message["data"]
    event_id, kind = data["orbistatsId"], data["dataType"]
    if not isinstance(event_id, str) or not event_id:
        raise ValueError("orbistatsId missing")
    if kind not in DATA_TYPES:
        raise ValueError("unknown dataType")
    if type(message.get("id")) is not int:
        raise ValueError("message id missing")
    problems = validate(data)
    if problems:
        raise ValueError(problems[0])
    updated = datetime.strptime(data["lastUpdate"], DATE_FORMAT)
    return Record.build(canonical([event_id, kind]),
                        int(updated.replace(tzinfo=timezone.utc).timestamp()),
                        message["id"], data)


class OrbistatsSource:
    def __init__(self, client):
        self.client = client

    def fetch(self, since: int, limit: int) -> Page:
        body = self.client.get_page(since, limit)
        cursor, messages = body.get("cursor"), body.get("messages")
        if type(cursor) is not int or not isinstance(messages, list):
            raise SourceError("unexpected response shape", retryable=False)
        records, rejected = [], []
        for message in messages:
            try:
                records.append(to_record(message))
            except (KeyError, TypeError, ValueError, AttributeError):
                rejected.append(message)
        if messages and cursor < since:
            raise SourceError("cursor moved backwards", retryable=False)
        return Page(since, cursor if messages else since,
                    tuple(records), tuple(rejected))
