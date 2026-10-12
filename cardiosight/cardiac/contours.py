"""Step 4: masks to contours in millimetres."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from cardiosight.models import Calibration, FrameTrace
from cardiosight.preprocess import Transform


def masks_to_traces(
    masks: NDArray[np.uint8], transform: Transform, calib: Calibration | None
) -> list[FrameTrace]:
    """Convert uint8 (T, S, S) masks to one FrameTrace per frame.

    Keeps the largest connected component, maps it back to image pixels with ``transform``,
    then to mm with ``calib`` (pixels if calib is None), and fits K spline control points.
    """
    raise NotImplementedError
