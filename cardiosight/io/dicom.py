"""DICOM ingestion with ultrasound region calibration."""

from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from cardiosight.models import Calibration, Loop, View

logger = logging.getLogger(__name__)

_UNIT_CM = 3  # DICOM PS3.3 C.8.5.5 Physical Units X/Y Direction code for centimetres
_DEFAULT_FPS = 30.0


def _to_grayscale_uint8(pixels: NDArray[np.generic]) -> NDArray[np.uint8]:
    """Convert raw DICOM pixel array to uint8 (T, H, W) grayscale."""
    arr = np.asarray(pixels)
    if arr.ndim == 2:
        arr = arr[np.newaxis, ...]
    elif arr.ndim == 4 and arr.shape[-1] in (3, 4):
        rgb = arr[..., :3].astype(np.float64)
        arr = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    elif arr.ndim != 3:
        raise ValueError(f"Unsupported DICOM pixel array shape: {arr.shape}")

    if arr.dtype == np.uint8:
        return arr

    arr_f = arr.astype(np.float64)
    lo = float(arr_f.min())
    hi = float(arr_f.max())
    if hi <= lo:
        return np.zeros(arr_f.shape, dtype=np.uint8)
    scaled = (arr_f - lo) / (hi - lo) * 255.0
    return np.clip(np.round(scaled), 0, 255).astype(np.uint8)


def _read_fps(dataset: object) -> float:
    """Extract frame rate (frames per second) from standard DICOM cine timing tags."""
    cine_rate = getattr(dataset, "CineRate", None)
    if cine_rate is not None:
        rate = float(cine_rate)
        if rate > 0:
            return rate

    frame_time = getattr(dataset, "FrameTime", None)
    if frame_time is not None:
        ft_ms = float(frame_time)
        if ft_ms > 0:
            return 1000.0 / ft_ms

    rec_rate = getattr(dataset, "RecommendedDisplayFrameRate", None)
    if rec_rate is not None:
        rate = float(rec_rate)
        if rate > 0:
            return rate

    logger.warning("No usable DICOM frame rate tag found; defaulting to %.1f fps.", _DEFAULT_FPS)
    return _DEFAULT_FPS


def read_us_calibration(dataset: object) -> Calibration | None:
    """Read mm per pixel from the Sequence of Ultrasound Regions (0018,6011).

    Uses Physical Delta X/Y (0018,602C / 0018,602E) after checking the physical unit codes;
    centimetres are converted to millimetres. Returns None when no usable region exists.
    ``dataset`` is a ``pydicom.Dataset``.
    """
    regions = getattr(dataset, "SequenceOfUltrasoundRegions", None)
    if not regions:
        return None

    for region in regions:
        unit_x = getattr(region, "PhysicalUnitsXDirection", None)
        unit_y = getattr(region, "PhysicalUnitsYDirection", None)
        delta_x = getattr(region, "PhysicalDeltaX", None)
        delta_y = getattr(region, "PhysicalDeltaY", None)

        if unit_x != _UNIT_CM or unit_y != _UNIT_CM:
            continue
        if delta_x is None or delta_y is None:
            continue

        mm_x = abs(float(delta_x)) * 10.0
        mm_y = abs(float(delta_y)) * 10.0
        if mm_x > 0.0 and mm_y > 0.0:
            return Calibration(mm_per_px_x=mm_x, mm_per_px_y=mm_y, source="dicom")

    return None


def load_dicom_loop(path: Path, view: View) -> Loop:
    """Load a multi-frame ultrasound DICOM file as a ``Loop``.

    Returns frames as uint8 (T, H, W) grayscale, fps from the file's frame timing, and the
    calibration from ``read_us_calibration``. No patient-identifying attributes are kept.
    """
    import pydicom

    path = Path(path)
    dataset = pydicom.dcmread(path)
    frames = _to_grayscale_uint8(dataset.pixel_array)
    fps = _read_fps(dataset)
    calib = read_us_calibration(dataset)
    return Loop(view=view, frames=frames, fps=fps, calib=calib)
