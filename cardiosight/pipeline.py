"""Pipeline orchestration (Diagram 3 in docs/ARCHITECTURE.md). Pure Python, no Qt."""

from __future__ import annotations

from cardiosight.models import Loop, Study
from cardiosight.seg import Segmenter


def analyse_loop(loop: Loop, segmenter: Segmenter) -> Loop:
    """Run steps 2 to 7 on one loop and return it with traces, phases and measurement filled in.

    Steps: preprocess.prepare -> segmenter.predict -> cardiac.contours.masks_to_traces
    -> qc.flag_frames -> cardiac.phases.detect_phases (skipped if loop.phases is pinned)
    -> cardiac.simpson.measure_view.
    """
    raise NotImplementedError


def analyse_study(study: Study, segmenter: Segmenter) -> Study:
    """Analyse every loop, then compute volumes (biplane if both views exist) and the 3D surface.

    Steps: analyse_loop per view -> cardiac.simpson.biplane or single_plane
    -> geometry.fit_surface.
    """
    raise NotImplementedError
