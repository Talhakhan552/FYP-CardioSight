"""Unit tests for loading and fitting the left ventricular template surface."""

from pathlib import Path

import numpy as np
import pytest

from cardiosight.geometry import TemplateModel, fit_surface, load_template
from cardiosight.models import FrameTrace, Loop, Study, View


def _synthetic_pyramid(length_mm: float = 80.0, radius_mm: float = 25.0):
    """Simple LV-like mesh in mm: square base at z = 0, apex at (0, 0, length_mm)."""
    vertices = np.array(
        [
            [radius_mm, 0.0, 0.0],
            [0.0, radius_mm, 0.0],
            [-radius_mm, 0.0, 0.0],
            [0.0, -radius_mm, 0.0],
            [0.0, 0.0, length_mm],
        ],
        dtype=np.float64,
    )
    faces = np.array(
        [
            [0, 1, 4],
            [1, 2, 4],
            [2, 3, 4],
            [3, 0, 4],
        ],
        dtype=np.int64,
    )
    return vertices, faces


def _half_ellipsoid_template(radius_mm: float = 25.0, length_mm: float = 80.0) -> TemplateModel:
    """Cylindrical-grid half-ellipsoid aligned with base at z = 0 and apex at +length_mm."""
    s_vals = np.linspace(0.0, 1.0, 21)
    th_vals = np.linspace(0.0, 2.0 * np.pi, 32, endpoint=False)
    verts = [
        [
            radius_mm * np.sqrt(max(0.0, 1.0 - s**2)) * np.cos(th),
            radius_mm * np.sqrt(max(0.0, 1.0 - s**2)) * np.sin(th),
            length_mm * s,
        ]
        for s in s_vals
        for th in th_vals
    ]
    faces = np.array([[0, 1, 2]], dtype=np.int64)
    return TemplateModel(vertices=np.asarray(verts, dtype=np.float64), faces=faces)


def _half_ellipse_contour(radius_mm: float, length_mm: float, n: int = 200) -> np.ndarray:
    """Closed half-ellipse contour in mm (base along y = 0, apex at (0, -length_mm))."""
    t = np.linspace(0.0, np.pi, n)
    arc = np.column_stack([radius_mm * np.cos(t), -length_mm * np.sin(t)])
    base = np.column_stack([np.linspace(-radius_mm, radius_mm, 40), np.zeros(40)])
    return np.vstack([arc, base[1:-1]])


def test_load_template_valid(tmp_path: Path) -> None:
    vertices, faces = _synthetic_pyramid(length_mm=80.0, radius_mm=25.0)
    npz_path = tmp_path / "template_lv.npz"
    np.savez(npz_path, vertices=vertices.astype(np.float32), faces=faces.astype(np.int32))

    model = load_template(npz_path)

    assert isinstance(model, TemplateModel)
    assert model.vertices.dtype == np.float64
    assert model.faces.dtype == np.int64
    assert model.vertices.shape == (5, 3)
    assert model.faces.shape == (4, 3)
    assert np.isclose(model.vertices[:, 2].min(), 0.0)
    assert model.vertices[:, 2].max() == pytest.approx(80.0)


def test_load_template_rejects_flipped_z(tmp_path: Path) -> None:
    vertices, faces = _synthetic_pyramid(length_mm=80.0, radius_mm=25.0)
    flipped = vertices * np.array([1.0, 1.0, -1.0])
    npz_path = tmp_path / "flipped.npz"
    np.savez(npz_path, vertices=flipped, faces=faces)

    with pytest.raises(ValueError, match="base at z = 0"):
        load_template(npz_path)


def test_load_template_rejects_missing_arrays(tmp_path: Path) -> None:
    npz_path = tmp_path / "incomplete.npz"
    np.savez(npz_path, vertices=np.zeros((3, 3)))

    with pytest.raises(ValueError, match="vertices"):
        load_template(npz_path)


def test_load_template_rejects_out_of_bounds_faces(tmp_path: Path) -> None:
    vertices, faces = _synthetic_pyramid()
    bad_faces = faces.copy()
    bad_faces[0, 0] = 99
    npz_path = tmp_path / "bad_faces.npz"
    np.savez(npz_path, vertices=vertices, faces=bad_faces)

    with pytest.raises(ValueError, match="out of bounds"):
        load_template(npz_path)


def test_fit_surface_recovers_known_ellipsoid() -> None:
    # Target half-ellipsoid: a = 30 mm (A4C), b = 20 mm (A2C), L = 80 mm.
    # At mid-ventricle (s = 0.5): rx = 30 * sqrt(0.75) = 25.98 mm, ry = 20 * sqrt(0.75) = 17.32 mm.
    template = _half_ellipsoid_template(radius_mm=25.0, length_mm=80.0)
    loop_a4c = Loop(
        view=View.A4C,
        frames=np.zeros((1, 8, 8), dtype=np.uint8),
        fps=30.0,
        traces=[FrameTrace(0, _half_ellipse_contour(30.0, 80.0), np.zeros((4, 2)))],
    )
    loop_a2c = Loop(
        view=View.A2C,
        frames=np.zeros((1, 8, 8), dtype=np.uint8),
        fps=30.0,
        traces=[FrameTrace(0, _half_ellipse_contour(20.0, 80.0), np.zeros((4, 2)))],
    )
    study = Study(study_id="synthetic", loops={View.A4C: loop_a4c, View.A2C: loop_a2c})

    mesh = fit_surface(study, template, n_phase_samples=8)

    assert mesh.vertices.shape == (8, len(template.vertices), 3)
    assert mesh.phase_grid.shape == (8,)
    assert mesh.observed.dtype == np.bool_
    assert mesh.observed.any() and not mesh.observed.all()

    mid = np.isclose(template.vertices[:, 2], 40.0)
    rx_fit = float(np.max(np.abs(mesh.vertices[0, mid, 0])))
    ry_fit = float(np.max(np.abs(mesh.vertices[0, mid, 1])))
    assert rx_fit == pytest.approx(30.0 * np.sqrt(0.75), abs=1.0)
    assert ry_fit == pytest.approx(20.0 * np.sqrt(0.75), abs=1.0)


def test_fit_surface_single_plane_fallback() -> None:
    template = _half_ellipsoid_template()
    loop_a4c = Loop(
        view=View.A4C,
        frames=np.zeros((2, 8, 8), dtype=np.uint8),
        fps=30.0,
        traces=[
            FrameTrace(0, _half_ellipse_contour(28.0, 80.0), np.zeros((4, 2))),
            FrameTrace(1, _half_ellipse_contour(22.0, 72.0), np.zeros((4, 2))),
        ],
    )
    study = Study(study_id="a4c-only", loops={View.A4C: loop_a4c})

    mesh = fit_surface(study, template, n_phase_samples=4)

    assert mesh.vertices.shape == (4, len(template.vertices), 3)
    assert np.all(np.isfinite(mesh.vertices))


def test_fit_surface_rejects_empty_study() -> None:
    with pytest.raises(ValueError, match="at least one loop"):
        fit_surface(Study(study_id="empty"), _half_ellipsoid_template())
