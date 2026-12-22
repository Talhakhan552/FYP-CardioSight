"""Radius-field template fit. The surface is an education and review aid, not a measurement."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from cardiosight.models import Study, SurfaceMesh, View

_N_SLICES = 20
_OBSERVED_ANGLE_TOL_RAD = float(np.deg2rad(15.0))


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


def _angular_basis(theta: NDArray[np.float64]) -> NDArray[np.float64]:
    """Low-order trigonometric basis (N, 4) for closed-form radius scaling."""
    return np.column_stack(
        [
            np.ones_like(theta),
            np.cos(theta),
            np.sin(theta),
            np.cos(2.0 * theta),
        ]
    )


def _extract_view_profile(
    points_mm: NDArray[np.float64], s_grid: NDArray[np.float64]
) -> tuple[float, NDArray[np.float64], NDArray[np.float64]]:
    """Extract long-axis length (mm) and positive/negative lateral radii along ``s_grid``."""
    pts = np.asarray(points_mm, dtype=np.float64)
    centered = pts - pts.mean(axis=0)
    _, _, vt = np.linalg.svd(centered, full_matrices=False)
    axis = vt[0]
    perp = np.array([-axis[1], axis[0]], dtype=np.float64)

    proj = centered @ axis
    lat = centered @ perp
    p_min, p_max = float(proj.min()), float(proj.max())
    span = max(p_max - p_min, 1e-6)

    low_mask = proj <= p_min + 0.2 * span
    high_mask = proj >= p_max - 0.2 * span
    low_width = float(np.ptp(lat[low_mask])) if np.any(low_mask) else 0.0
    high_width = float(np.ptp(lat[high_mask])) if np.any(high_mask) else 0.0
    if high_width > low_width:
        proj = -proj
        lat = -lat
        p_min, p_max = float(proj.min()), float(proj.max())
        span = max(p_max - p_min, 1e-6)

    s_pts = (proj - p_min) / span
    s_next = np.roll(s_pts, -1)
    lat_next = np.roll(lat, -1)

    r_pos = np.zeros(len(s_grid), dtype=np.float64)
    r_neg = np.zeros(len(s_grid), dtype=np.float64)
    for k, sk in enumerate(s_grid):
        mask = ((s_pts <= sk) & (s_next >= sk)) | ((s_next <= sk) & (s_pts >= sk))
        hits: list[float] = []
        for i in np.nonzero(mask)[0]:
            ds = s_next[i] - s_pts[i]
            if abs(ds) < 1e-12:
                hits.extend([float(lat[i]), float(lat_next[i])])
            else:
                t = (sk - s_pts[i]) / ds
                hits.append(float(lat[i] + t * (lat_next[i] - lat[i])))
        if hits:
            r_pos[k] = max(0.0, max(hits))
            r_neg[k] = max(0.0, -min(hits))

    return span, r_pos, r_neg


def fit_surface(study: Study, template: TemplateModel, n_phase_samples: int = 20) -> SurfaceMesh:
    """Fit the template to the traced boundaries at each normalised cardiac phase.

    Both loops are resampled onto a common phase axis first. At each disc height the template's
    angular radius profile is fitted to the four observed radii by closed-form least squares,
    assuming orthogonal planes as Simpson's method does.
    """
    if n_phase_samples < 1:
        raise ValueError("n_phase_samples must be at least 1.")

    views = [v for v in (View.A4C, View.A2C) if v in study.loops and study.loops[v].traces]
    if not views:
        raise ValueError("Study must contain at least one loop with traces.")

    s_grid = np.linspace(0.025, 0.975, _N_SLICES, dtype=np.float64)
    phase_grid = np.linspace(0.0, 1.0, n_phase_samples, endpoint=False, dtype=np.float64)

    obs_angles: list[float] = []
    obs_radii: dict[float, NDArray[np.float64]] = {}
    lengths: list[NDArray[np.float64]] = []

    for view in views:
        traces = sorted(study.loops[view].traces, key=lambda tr: tr.frame)
        n_tr = len(traces)
        t_src = np.linspace(0.0, 1.0, n_tr, endpoint=False, dtype=np.float64)

        l_arr = np.empty(n_tr, dtype=np.float64)
        rp_arr = np.empty((n_tr, _N_SLICES), dtype=np.float64)
        rn_arr = np.empty((n_tr, _N_SLICES), dtype=np.float64)
        for i, tr in enumerate(traces):
            l_arr[i], rp_arr[i], rn_arr[i] = _extract_view_profile(tr.points_mm, s_grid)

        if n_tr == 1:
            l_res = np.repeat(l_arr, n_phase_samples)
            rp_res = np.repeat(rp_arr, n_phase_samples, axis=0)
            rn_res = np.repeat(rn_arr, n_phase_samples, axis=0)
        else:
            t_wrap = np.concatenate([t_src, [1.0]])
            l_res = np.interp(phase_grid, t_wrap, np.concatenate([l_arr, [l_arr[0]]]))
            rp_res = np.column_stack(
                [
                    np.interp(phase_grid, t_wrap, np.concatenate([rp_arr[:, k], [rp_arr[0, k]]]))
                    for k in range(_N_SLICES)
                ]
            )
            rn_res = np.column_stack(
                [
                    np.interp(phase_grid, t_wrap, np.concatenate([rn_arr[:, k], [rn_arr[0, k]]]))
                    for k in range(_N_SLICES)
                ]
            )

        lengths.append(l_res)
        if view == View.A4C:
            obs_angles.extend([0.0, np.pi])
            obs_radii[0.0] = rp_res
            obs_radii[np.pi] = rn_res
        else:
            obs_angles.extend([0.5 * np.pi, -0.5 * np.pi])
            obs_radii[0.5 * np.pi] = rp_res
            obs_radii[-0.5 * np.pi] = rn_res

    mean_length = np.mean(lengths, axis=0)

    verts_t = np.asarray(template.vertices, dtype=np.float64)
    z_t = verts_t[:, 2]
    l_t = max(float(z_t.max()), 1e-6)
    s_t = np.clip(z_t / l_t, 0.0, 1.0)
    r_t = np.hypot(verts_t[:, 0], verts_t[:, 1])
    theta_t = np.arctan2(verts_t[:, 1], verts_t[:, 0])

    basis_obs = _angular_basis(np.asarray(obs_angles, dtype=np.float64))
    basis_vert = _angular_basis(theta_t)

    # Precompute median template radius at each slice height
    r_ref = np.ones(_N_SLICES, dtype=np.float64)
    for k, sk in enumerate(s_grid):
        near = np.abs(s_t - sk) < 0.06
        if np.any(near):
            med = float(np.median(r_t[near]))
            if med > 1e-6:
                r_ref[k] = med

    out_verts = np.empty((n_phase_samples, len(verts_t), 3), dtype=np.float64)
    for p in range(n_phase_samples):
        slice_coeffs = np.zeros((_N_SLICES, 4), dtype=np.float64)
        for k in range(_N_SLICES):
            y = np.array([obs_radii[a][p, k] / r_ref[k] for a in obs_angles], dtype=np.float64)
            coeffs, _, _, _ = np.linalg.lstsq(basis_obs, y, rcond=None)
            slice_coeffs[k] = coeffs

        c_vert = np.column_stack([np.interp(s_t, s_grid, slice_coeffs[:, j]) for j in range(4)])
        scale = np.clip(np.sum(c_vert * basis_vert, axis=1), 0.0, None)
        r_new = r_t * scale

        out_verts[p, :, 0] = r_new * np.cos(theta_t)
        out_verts[p, :, 1] = r_new * np.sin(theta_t)
        out_verts[p, :, 2] = s_t * mean_length[p]

    observed = np.zeros(len(verts_t), dtype=bool)
    for a in obs_angles:
        diff = np.abs(np.angle(np.exp(1j * (theta_t - a))))
        observed |= diff <= _OBSERVED_ANGLE_TOL_RAD

    return SurfaceMesh(
        vertices=out_verts,
        faces=np.asarray(template.faces, dtype=np.int64).copy(),
        observed=observed,
        phase_grid=phase_grid,
    )
