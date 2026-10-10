# src/analysis/simpson_ef.py
# WHY: Implements Simpson's Method of Discs to calculate ventricular volume and Ejection Fraction.

import numpy as np


def compute_simpson_volume(mask_a4c: np.ndarray, mask_a2c: np.ndarray = None,
                           pixel_spacing_mm: float = 1.0, num_discs: int = 20) -> float:
    """Calculates heart volume in milliliters (mL) using disc integration."""
    rows_a4c = np.where(mask_a4c.any(axis=1))[0]
    if len(rows_a4c) == 0:
        return 0.0

    top, bottom = rows_a4c[0], rows_a4c[-1]
    length_pixels = bottom - top
    disc_height = (length_pixels / num_discs) * (pixel_spacing_mm / 10.0)  # cm

    slice_positions = np.linspace(top, bottom, num_discs + 1).astype(int)
    total_volume_ml = 0.0

    for i in range(num_discs):
        y_pos = int((slice_positions[i] + slice_positions[i+1]) / 2)
        disc_a4c_width = np.sum(mask_a4c[y_pos, :]) * (pixel_spacing_mm / 10.0)

        if mask_a2c is not None and np.sum(mask_a2c) > 0:
            disc_a2c_width = np.sum(
                mask_a2c[y_pos, :]) * (pixel_spacing_mm / 10.0)
        else:
            disc_a2c_width = disc_a4c_width

        disc_volume = (np.pi / 4.0) * disc_a4c_width * \
            disc_a2c_width * disc_height
        total_volume_ml += disc_volume

    return float(total_volume_ml)


def calculate_ejection_fraction(edv: float, esv: float) -> float:
    """EF (%) = ((LVEDV - LVESV) / LVEDV) * 100"""
    if edv <= 0:
        return 0.0
    ef = ((edv - esv) / edv) * 100.0
    return float(np.clip(ef, 0.0, 100.0))
