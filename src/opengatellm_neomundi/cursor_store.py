"""Where the poll cursor survives a process restart.

Without this, a crash-restart of the poller re-adopts whatever `after`
default the caller passes in (or the beginning of time) and replays every
row OpenGateLLM ever wrote -- cheap for a test instance, not acceptable
once billed submissions are involved. See docs/QUALIFICATION_PLAN.md §2
(traceability) and §3 (resilience), where this gap was first named.

This does not make delivery exactly-once: a crash between a confirmed
sink.submit() and the following save() still replays that one row on
restart. It closes the far larger gap (replaying everything), not that
smaller one -- which stays named in QUALIFICATION_PLAN.md, not hidden.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Protocol


class CursorStore(Protocol):
    def load(self) -> tuple[datetime, str] | None: ...
    def save(self, cursor: tuple[datetime, str]) -> None: ...


class InMemoryCursorStore:
    """Default when no store is given: does not survive a restart.

    Explicit, not silent -- a caller that wants restart-safety must opt
    into FileCursorStore (or their own CursorStore) themselves.
    """

    def __init__(self) -> None:
        self._cursor: tuple[datetime, str] | None = None

    def load(self) -> tuple[datetime, str] | None:
        return self._cursor

    def save(self, cursor: tuple[datetime, str]) -> None:
        self._cursor = cursor


class FileCursorStore:
    """Persists the cursor as one JSON object on disk.

    Writes to a temp file then renames over the target -- a crash mid-write
    leaves either the old cursor or the new one, never a half-written file.
    """

    def __init__(self, path: Path | str) -> None:
        self._path = Path(path)

    def load(self) -> tuple[datetime, str] | None:
        if not self._path.exists():
            return None
        data = json.loads(self._path.read_text(encoding="utf-8"))
        return (datetime.fromisoformat(data["created"]), data["id"])

    def save(self, cursor: tuple[datetime, str]) -> None:
        created, row_id = cursor
        payload = json.dumps({"created": created.isoformat(), "id": row_id})
        tmp_path = self._path.with_suffix(self._path.suffix + ".tmp")
        tmp_path.write_text(payload, encoding="utf-8")
        tmp_path.replace(self._path)
