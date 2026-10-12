"""Step 6: end-diastole and end-systole detection from the cavity-area curve."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from cardiosight.models import FrameTrace, PhaseSelection


def cavity_area_curve(traces: list[FrameTrace]) -> NDArray[np.float64]:
    """Return float64 (T,) enclosed area per frame, in mm^2 (px^2 if uncalibrated)."""
    raise NotImplementedError


def detect_phases(area: NDArray[np.float64], fps: float) -> PhaseSelection:
    """Smooth the area curve and pick ED (maximum) and ES (minimum) within one cardiac cycle.

    Returns ``PhaseSelection(origin="auto", pinned=False)``. Callers must not replace a pinned
    selection with this result.
    """
    raise NotImplementedError
