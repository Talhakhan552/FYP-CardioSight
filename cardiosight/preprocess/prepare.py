"""Turn raw loop frames into network input, keeping the inverse transform."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from cardiosight.models import Loop

INPUT_SIZE = 256  # pixels per side; open decision O-01


@dataclass(frozen=True)
class Transform:
    """Maps network-input pixel coordinates back to original image pixels.

    crop: (x0, y0, width, height) of the crop in original pixels.
    scale_x, scale_y: original pixels per network pixel.
    """

    crop: tuple[int, int, int, int]
    scale_x: float
    scale_y: float

    def to_image(self, points: NDArray[np.float64]) -> NDArray[np.float64]:
        """Map float64 (N, 2) network-space x/y points to original image pixels."""
        raise NotImplementedError


def sector_mask(frames: NDArray[np.uint8]) -> NDArray[np.bool_]:
    """Return a bool (H, W) mask of the ultrasound sector, excluding text and ECG overlays."""
    raise NotImplementedError


def prepare(loop: Loop) -> tuple[NDArray[np.float32], Transform]:
    """Return network input float32 (T, 1, INPUT_SIZE, INPUT_SIZE) in [0, 1] and its Transform."""
    raise NotImplementedError
