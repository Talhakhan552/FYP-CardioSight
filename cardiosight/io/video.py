"""Video ingestion (MP4, AVI). Video carries no calibration."""

from __future__ import annotations

from pathlib import Path

from cardiosight.models import Loop, View


def load_video_loop(path: Path, view: View) -> Loop:
    """Load a video as a ``Loop`` with frames uint8 (T, H, W) grayscale and ``calib=None``.

    The user may calibrate manually later; until then the loop yields LVEF only.
    """
    raise NotImplementedError
