"""Analytic checks for the method of discs.

These are written before the implementation. Each is marked xfail(strict=True): it is expected
to raise NotImplementedError now, and the run turns red as a reminder once the stub works, so
the marker is removed in the same change that implements the function.
"""

import numpy as np
import pytest

from cardiosight.cardiac.simpson import N_DISCS, disc_diameters, simpson_biplane_ml

pending = pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="stub")


def half_ellipse_contour(radius_mm: float, length_mm: float, n: int = 400) -> np.ndarray:
    """Closed contour: a half-ellipse from hinge (r, 0) over the apex (0, -L) to (-r, 0),
    closed by the straight mitral line. Image y points down, so the apex has negative y."""
    t = np.linspace(0.0, np.pi, n)
    arc = np.column_stack([radius_mm * np.cos(t), -length_mm * np.sin(t)])
    base = np.column_stack([np.linspace(-radius_mm, radius_mm, n // 4), np.zeros(n // 4)])
    return np.vstack([arc, base[1:-1]])


@pending
def test_cylinder_volume():
    # Constant diameter d over length L: V = pi/4 * d^2 * L. d = 40 mm, L = 80 mm -> 100.53 mL.
    d = np.full(N_DISCS, 40.0)
    assert simpson_biplane_ml(d, d, 80.0, 80.0) == pytest.approx(np.pi / 4 * 40**2 * 80 / 1000)


@pending
def test_half_ellipsoid_volume():
    # Half-ellipsoid with semi-axes a = 25 mm (A4C), b = 20 mm (A2C), length L = 80 mm:
    # V = 2/3 * pi * a * b * L = 83.78 mL. Allow 2% for landmark detection and disc sampling.
    length_a, diam_a = disc_diameters(half_ellipse_contour(25.0, 80.0))
    length_b, diam_b = disc_diameters(half_ellipse_contour(20.0, 80.0))
    assert length_a == pytest.approx(80.0, rel=0.01)
    volume = simpson_biplane_ml(diam_a, diam_b, length_a, length_b)
    assert volume == pytest.approx(2 / 3 * np.pi * 25 * 20 * 80 / 1000, rel=0.02)
