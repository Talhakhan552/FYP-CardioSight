"""Holds the open Study and its undo stack."""

from __future__ import annotations

from cardiosight.models import Study


class StudySession:
    """Owns the current Study. The interface reads from it; only CorrectionManager changes it."""

    def __init__(self) -> None:
        self.study: Study | None = None
