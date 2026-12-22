"""Video ingestion (MP4, AVI). Video carries no calibration."""

from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

from cardiosight.models import Loop, View

_DEFAULT_FPS = 30.0


def load_video_loop(path: Path, view: View) -> Loop:
    """Load a video as a ``Loop`` with frames uint8 (T, H, W) grayscale and ``calib=None``.

    The user may calibrate manually later; until then the loop yields LVEF only.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Video file not found: {path}")

    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise ValueError(f"Could not open video file: {path}")

    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS))
        if not np.isfinite(fps) or fps <= 0.0:
            fps = _DEFAULT_FPS

        frames: list[np.ndarray] = []
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if frame.ndim == 3:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            frames.append(frame.astype(np.uint8, copy=False))
    finally:
        cap.release()

    if not frames:
        raise ValueError(f"Video file contains no readable frames: {path}")

    return Loop(view=view, frames=np.stack(frames, axis=0), fps=fps, calib=None)
