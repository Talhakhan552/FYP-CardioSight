"""Shared data model for CardioSight (Diagram 5 in docs/ARCHITECTURE.md).

This module is the contract between all four team members. Change field names or types only by
team agreement, and record the change in docs/DECISIONS.md.

Units: all geometry is in millimetres when the loop has a ``Calibration``. A loop without one
(video input) keeps contours in pixels, yields LVEF only, and reports volumes as ``None``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Literal

import numpy as np
from numpy.typing import NDArray


class View(StrEnum):
    """Apical view of a loop."""

    A4C = "A4C"
    A2C = "A2C"


class Phase(StrEnum):
    """Cardiac phase used for volumes."""

    ED = "ED"
    ES = "ES"


@dataclass(frozen=True)
class Calibration:
    """Physical size of one pixel."""

    mm_per_px_x: float
    mm_per_px_y: float
    source: Literal["dicom", "manual"]


@dataclass
class FrameTrace:
    """Endocardial boundary on one frame.

    points_mm: float64 (N, 2), closed contour in image x/y, mm (pixels if the loop is uncalibrated).
    control_pts: float64 (K, 2), editable spline control points in the same units.
    flag: reason the frame needs review, or None.
    """

    frame: int
    points_mm: NDArray[np.float64]
    control_pts: NDArray[np.float64]
    origin: Literal["auto", "edited"] = "auto"
    flag: str | None = None


@dataclass
class PhaseSelection:
    """End-diastolic and end-systolic frame indices. A pinned selection is never auto-changed."""

    ed: int
    es: int
    origin: Literal["auto", "user"] = "auto"
    pinned: bool = False


@dataclass
class ViewMeasurement:
    """Single-view method-of-discs measurements.

    diam_mm: per phase, float64 (N_DISCS,) disc diameters along the long axis.
    volume_ml: per phase, single-plane volume; None when the loop is uncalibrated.
    """

    length_mm: dict[Phase, float]
    diam_mm: dict[Phase, NDArray[np.float64]]
    volume_ml: dict[Phase, float | None]


@dataclass
class Loop:
    """One echocardiography loop and everything derived from it.

    frames: uint8 (T, H, W) grayscale.
    """

    view: View
    frames: NDArray[np.uint8]
    fps: float
    calib: Calibration | None = None
    traces: list[FrameTrace] = field(default_factory=list)
    phases: PhaseSelection | None = None
    measurement: ViewMeasurement | None = None

    @property
    def n_frames(self) -> int:
        return int(self.frames.shape[0])


@dataclass
class BiplaneResult:
    """Volumes and LVEF. Volumes are None when any loop used is uncalibrated."""

    edv_ml: float | None
    esv_ml: float | None
    lvef_pct: float
    method: Literal["biplane", "single-plane"]
    warnings: list[str] = field(default_factory=list)


@dataclass
class SurfaceMesh:
    """Animated 3D surface for education and review, never a source of clinical volumes.

    vertices: float64 (P, V, 3) in mm, one vertex set per phase sample.
    faces: int64 (F, 3) triangle indices.
    observed: bool (V,), True where a vertex lies near one of the measured planes.
    phase_grid: float64 (P,), normalised cardiac phase in [0, 1).
    """

    vertices: NDArray[np.float64]
    faces: NDArray[np.int64]
    observed: NDArray[np.bool_]
    phase_grid: NDArray[np.float64]


@dataclass
class AuditEntry:
    """One user correction, stored as whole traces so it can be replayed or undone exactly."""

    time: datetime
    view: View
    frame: int
    before: FrameTrace
    after: FrameTrace
    lvef_before: float | None
    lvef_after: float | None


@dataclass
class Study:
    """A study: up to one loop per view, plus results and the audit trail."""

    study_id: str
    loops: dict[View, Loop] = field(default_factory=dict)
    result: BiplaneResult | None = None
    mesh: SurfaceMesh | None = None
    audit: list[AuditEntry] = field(default_factory=list)
