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
    """Load the pre-extracted template surface shipped with the application.

    Expects an ``.npz`` archive with ``vertices`` (V, 3) in mm and ``faces`` (F, 3) triangle
    indices, aligned so the base sits at ``z = 0`` and the apex points along ``+z``.
    """
    path = Path(path)
    with np.load(path) as data:
        if "vertices" not in data or "faces" not in data:
            raise ValueError(f"Template file {path} must contain 'vertices' and 'faces' arrays.")
        vertices = np.asarray(data["vertices"], dtype=np.float64)
        faces = np.asarray(data["faces"], dtype=np.int64)

    if vertices.ndim != 2 or vertices.shape[1] != 3 or vertices.shape[0] == 0:
        raise ValueError(f"Expected vertices with shape (V, 3), got {vertices.shape}.")
    if not np.all(np.isfinite(vertices)):
        raise ValueError("Template vertices must be finite.")
    if faces.ndim != 2 or faces.shape[1] != 3 or faces.shape[0] == 0:
        raise ValueError(f"Expected faces with shape (F, 3), got {faces.shape}.")
    if faces.min() < 0 or faces.max() >= vertices.shape[0]:
        raise ValueError("Face indices are out of bounds for template vertices.")

    z_min = float(vertices[:, 2].min())
    z_max = float(vertices[:, 2].max())
    if not np.isclose(z_min, 0.0, atol=1e-3) or z_max <= 0.0:
        raise ValueError(
            "Template must be aligned with base at z = 0 and apex on +z "
            f"(got z in [{z_min}, {z_max}])."
        )

    return TemplateModel(vertices=vertices, faces=faces)


def fit_surface(study: Study, template: TemplateModel, n_phase_samples: int = 20) -> SurfaceMesh:
    """Fit the template to the traced boundaries at each normalised cardiac phase.

    Both loops are resampled onto a common phase axis first. At each disc height the template's
    angular radius profile is fitted to the four observed radii by closed-form least squares,
    assuming orthogonal planes as Simpson's method does.
    """
    raise NotImplementedError
