"""ReportLab PDF report. reportlab is imported lazily inside write_report."""

from __future__ import annotations

from pathlib import Path

from cardiosight.models import Study


def write_report(study: Study, path: Path) -> None:
    """Write a report with measurements, annotated ED/ES frames, method statement and
    ``cardiosight.DISCLAIMER``. Never include patient-identifying information.
    """
    raise NotImplementedError
