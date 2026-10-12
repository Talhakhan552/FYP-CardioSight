"""Radius-field template fit. The surface is an education and review aid, not a measurement."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from cardiosight.models import Study, SurfaceMesh


@dataclass(frozen=True)
class TemplateModel:
    """Mean left ventricular endocardial surface of the shape model.

    vertices: float64 (V, 3) in mm, long axis along +z from base (z = 0) to apex.
    faces: int64 (F, 3).
    """

    vertices: NDArray[np.float64]
    faces: NDArray[np.int64]


def load_template(path: Path) -> TemplateModel:
    """Load the pre-extracted template surface shipped with the application."""
    raise NotImplementedError


def fit_surface(study: Study, template: TemplateModel, n_phase_samples: int = 20) -> SurfaceMesh:
    """Fit the template to the traced boundaries at each normalised cardiac phase.

    Both loops are resampled onto a common phase axis first. At each disc height the template's
    angular radius profile is fitted to the four observed radii by closed-form least squares,
    assuming orthogonal planes as Simpson's method does.
    """
    raise NotImplementedError
