"""Append-only audit log, stored as JSON Lines (one file per study; proposed decision D-10)."""

from __future__ import annotations

from pathlib import Path

from cardiosight.models import AuditEntry


class AuditLog:
    """Writes each AuditEntry as one JSON line. Never rewrites earlier lines."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def append(self, entry: AuditEntry) -> None:
        raise NotImplementedError
