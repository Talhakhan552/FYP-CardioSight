"""Unit tests for loading the left ventricular template surface."""

from pathlib import Path

import numpy as np
import pytest

from cardiosight.geometry import TemplateModel, load_template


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


def test_load_template_valid(tmp_path: Path) -> None:
    vertices, faces = _synthetic_pyramid(length_mm=80.0, radius_mm=25.0)
    npz_path = tmp_path / "template_lv.npz"
    # Save as float32/int32 to confirm loader normalises dtypes.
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
