"""Runs the analysis pipeline off the GUI thread and reports through Qt signals."""

from __future__ import annotations


class AnalysisWorker:
    """Placeholder. Implement as a QObject moved to a QThread, with progress and finished signals
    wrapping ``cardiosight.pipeline.analyse_study``.
    """
