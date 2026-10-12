"""The shared data model builds with sensible defaults."""

import numpy as np

from cardiosight import DISCLAIMER
from cardiosight.models import BiplaneResult, Calibration, Loop, Study, View


def test_study_holds_two_views():
    frames = np.zeros((40, 300, 400), dtype=np.uint8)
    a4c = Loop(View.A4C, frames, fps=30.0, calib=Calibration(0.3, 0.15, "dicom"))
    a2c = Loop(View.A2C, frames, fps=30.0)
    study = Study("synthetic-001", loops={View.A4C: a4c, View.A2C: a2c})

    assert study.loops[View.A4C].n_frames == 40
    assert study.loops[View.A2C].calib is None
    assert study.result is None and study.mesh is None and study.audit == []


def test_uncalibrated_result_has_no_volumes():
    result = BiplaneResult(edv_ml=None, esv_ml=None, lvef_pct=55.0, method="biplane")
    assert result.edv_ml is None and result.warnings == []


def test_disclaimer_makes_no_diagnostic_claim():
    assert "not intended for diagnosis" in DISCLAIMER
