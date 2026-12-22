"""Runs the analysis pipeline off the GUI thread and reports through Qt signals."""

from __future__ import annotations

from PySide6.QtCore import QObject, Signal, Slot

from cardiosight.geometry.template_fit import TemplateModel
from cardiosight.models import Study
from cardiosight.pipeline import analyse_study
from cardiosight.seg import Segmenter


class AnalysisWorker(QObject):
    """QObject moved to a QThread, wrapping ``cardiosight.pipeline.analyse_study``."""

    progress = Signal(str)
    finished = Signal(object)
    failed = Signal(str)

    def __init__(
        self,
        study: Study,
        segmenter: Segmenter,
        template: TemplateModel | None = None,
    ) -> None:
        super().__init__()
        self._study = study
        self._segmenter = segmenter
        self._template = template

    @Slot()
    def run(self) -> None:
        """Execute ``analyse_study`` on the worker thread and emit the outcome."""
        try:
            self.progress.emit("Running left ventricle analysis...")
            result = analyse_study(self._study, self._segmenter, template=self._template)
            self.finished.emit(result)
        except Exception as exc:
            self.failed.emit(str(exc))
