"""Steps 7 and 8: method of discs and Simpson's biplane volumes.

Biplane volume (chamber-quantification guideline):

    V = pi / 4 * sum_i(a_i * b_i) * L / N

with a_i, b_i the disc diameters in the A4C and A2C views, L the long-axis length and N = 20.
Volumes in mm^3 are divided by 1000 to give mL.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from cardiosight.models import BiplaneResult, Loop, ViewMeasurement

N_DISCS = 20
LENGTH_MISMATCH_WARNING = 0.10  # fraction; initial value, see D-05


@dataclass(frozen=True)
class Landmarks:
    """Apex and the two mitral annular hinge points, each float64 (2,) in mm."""

    apex: NDArray[np.float64]
    hinge_1: NDArray[np.float64]
    hinge_2: NDArray[np.float64]


def find_landmarks(points_mm: NDArray[np.float64]) -> Landmarks:
    """Locate the apex and annular hinge points on a closed contour float64 (N, 2)."""
    raise NotImplementedError


def disc_diameters(
    points_mm: NDArray[np.float64], n_discs: int = N_DISCS
) -> tuple[float, NDArray[np.float64]]:
    """Return (long-axis length in mm, disc diameters float64 (n_discs,) in mm).

    The long axis runs from the midpoint of the hinge points to the apex. Each diameter is the
    contour width perpendicular to the long axis at the centre of its disc.
    """
    raise NotImplementedError


def simpson_single_plane_ml(diam_mm: NDArray[np.float64], length_mm: float) -> float:
    """Single-plane volume in mL: pi / 4 * sum(d_i^2) * L / N / 1000."""
    raise NotImplementedError


def simpson_biplane_ml(
    diam_a_mm: NDArray[np.float64],
    diam_b_mm: NDArray[np.float64],
    length_a_mm: float,
    length_b_mm: float,
) -> float:
    """Biplane volume in mL. The rule for combining the two lengths is open decision O-03."""
    raise NotImplementedError


def measure_view(loop: Loop) -> ViewMeasurement:
    """Measure length and disc diameters at the loop's ED and ES frames."""
    raise NotImplementedError


def biplane(a4c: ViewMeasurement, a2c: ViewMeasurement, calibrated: bool) -> BiplaneResult:
    """Compute EDV, ESV and LVEF by Simpson's biplane method, with length-mismatch warnings.

    When ``calibrated`` is False, volumes are None and only LVEF is reported.
    """
    raise NotImplementedError


def single_plane(measurement: ViewMeasurement, calibrated: bool) -> BiplaneResult:
    """Single-plane fallback when only one view is available."""
    raise NotImplementedError
