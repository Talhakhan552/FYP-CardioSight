"""DICOM ingestion with ultrasound region calibration."""

from __future__ import annotations

from pathlib import Path

from cardiosight.models import Calibration, Loop, View


def load_dicom_loop(path: Path, view: View) -> Loop:
    """Load a multi-frame ultrasound DICOM file as a ``Loop``.

    Returns frames as uint8 (T, H, W) grayscale, fps from the file's frame timing, and the
    calibration from ``read_us_calibration``. No patient-identifying attributes are kept.
    """
    raise NotImplementedError


def read_us_calibration(dataset: object) -> Calibration | None:
    """Read mm per pixel from the Sequence of Ultrasound Regions (0018,6011).

    Uses Physical Delta X/Y (0018,602C / 0018,602E) after checking the physical unit codes;
    centimetres are converted to millimetres. Returns None when no usable region exists.
    ``dataset`` is a ``pydicom.Dataset``.
    """
    raise NotImplementedError
