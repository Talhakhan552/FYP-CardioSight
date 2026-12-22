"""Pipeline orchestration (Diagram 3 in docs/ARCHITECTURE.md). Pure Python, no Qt."""

from __future__ import annotations

from cardiosight.cardiac.contours import masks_to_traces
from cardiosight.cardiac.phases import cavity_area_curve, detect_phases
from cardiosight.cardiac.simpson import biplane, measure_view, single_plane
from cardiosight.geometry.template_fit import TemplateModel, fit_surface
from cardiosight.models import Loop, Study, View
from cardiosight.preprocess.prepare import prepare
from cardiosight.qc.flags import flag_frames
from cardiosight.seg import Segmenter


def analyse_loop(loop: Loop, segmenter: Segmenter) -> Loop:
    """Run steps 2 to 7 on one loop and return it with traces, phases and measurement filled in.

    Steps: preprocess.prepare -> segmenter.predict -> cardiac.contours.masks_to_traces
    -> qc.flag_frames -> cardiac.phases.detect_phases (skipped if loop.phases is pinned)
    -> cardiac.simpson.measure_view.
    """
    net_input, transform = prepare(loop)
    masks = segmenter.predict(net_input)
    traces = masks_to_traces(masks, transform, loop.calib)
    loop.traces = flag_frames(traces)

    if loop.phases is None or not loop.phases.pinned:
        area = cavity_area_curve(loop.traces)
        loop.phases = detect_phases(area, loop.fps)

    loop.measurement = measure_view(loop)
    return loop


def analyse_study(
    study: Study,
    segmenter: Segmenter,
    template: TemplateModel | None = None,
) -> Study:
    """Analyse every loop, then compute volumes (biplane if both views exist) and the 3D surface.

    Steps: analyse_loop per view -> cardiac.simpson.biplane or single_plane
    -> geometry.fit_surface (left as None when no template is provided).
    """
    if not study.loops:
        raise ValueError("Study must contain at least one loop.")

    for view, loop in study.loops.items():
        study.loops[view] = analyse_loop(loop, segmenter)

    has_a4c = View.A4C in study.loops and study.loops[View.A4C].measurement is not None
    has_a2c = View.A2C in study.loops and study.loops[View.A2C].measurement is not None

    if has_a4c and has_a2c:
        a4c = study.loops[View.A4C]
        a2c = study.loops[View.A2C]
        calibrated = a4c.calib is not None and a2c.calib is not None
        study.result = biplane(a4c.measurement, a2c.measurement, calibrated=calibrated)
    elif has_a4c:
        a4c = study.loops[View.A4C]
        study.result = single_plane(a4c.measurement, calibrated=a4c.calib is not None)
    elif has_a2c:
        a2c = study.loops[View.A2C]
        study.result = single_plane(a2c.measurement, calibrated=a2c.calib is not None)

    if template is not None:
        study.mesh = fit_surface(study, template)
    else:
        study.mesh = None

    return study
