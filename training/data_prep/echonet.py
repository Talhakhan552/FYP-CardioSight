"""Convert EchoNet-Dynamic VolumeTracings.csv coordinates into binary LV masks."""

from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True)
class EchoNetSample:
    """One traced frame from EchoNet-Dynamic.

    image: uint8 (H, W) grayscale frame.
    mask: uint8 (H, W) binary LV cavity mask (0 background, 1 LV cavity).
    """

    filename: str
    frame: int
    image: NDArray[np.uint8]
    mask: NDArray[np.uint8]


def load_volume_tracings(csv_path: Path) -> dict[str, dict[int, NDArray[np.float64]]]:
    """Parse VolumeTracings.csv into ``{filename: {frame_idx: (K, 4) [x1, y1, x2, y2]}}``."""
    csv_path = Path(csv_path)
    grouped: dict[str, dict[int, list[list[float]]]] = defaultdict(lambda: defaultdict(list))

    with csv_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"FileName", "X1", "Y1", "X2", "Y2", "Frame"}
        if reader.fieldnames is None or not required.issubset(reader.fieldnames):
            raise ValueError(f"Expected columns {sorted(required)} in {csv_path}.")
        for row in reader:
            fname = row["FileName"].strip()
            frame_idx = int(float(row["Frame"]))
            grouped[fname][frame_idx].append(
                [float(row["X1"]), float(row["Y1"]), float(row["X2"]), float(row["Y2"])]
            )

    return {
        fname: {frame_idx: np.asarray(rows, dtype=np.float64) for frame_idx, rows in frames.items()}
        for fname, frames in grouped.items()
    }


def tracings_to_polygon(segments: NDArray[np.float64]) -> NDArray[np.float64]:
    """Order EchoNet (K, 4) ``[x1, y1, x2, y2]`` segments into a closed (2K, 2) polygon."""
    segs = np.asarray(segments, dtype=np.float64)
    if segs.ndim != 2 or segs.shape[1] != 4 or segs.shape[0] < 2:
        raise ValueError(f"Expected segments with shape (K>=2, 4), got {segs.shape}.")
    side_a = segs[:, :2]
    side_b = segs[::-1, 2:]
    return np.vstack([side_a, side_b])


def rasterize_polygon(segments: NDArray[np.float64], height: int, width: int) -> NDArray[np.uint8]:
    """Fill an EchoNet tracing polygon into a binary uint8 (H, W) mask with values {0, 1}."""
    polygon = tracings_to_polygon(segments)
    pts = np.round(polygon).astype(np.int32)
    pts[:, 0] = np.clip(pts[:, 0], 0, width - 1)
    pts[:, 1] = np.clip(pts[:, 1], 0, height - 1)

    mask = np.zeros((height, width), dtype=np.uint8)
    cv2.fillPoly(mask, [pts.reshape((-1, 1, 2))], color=1)
    return mask


def load_echonet_samples(
    videos_dir: Path, tracings_csv: Path, max_videos: int | None = None
) -> list[EchoNetSample]:
    """Read traced frames and binary LV masks from an EchoNet-Dynamic directory."""
    videos_dir = Path(videos_dir)
    tracings = load_volume_tracings(tracings_csv)
    samples: list[EchoNetSample] = []

    filenames = sorted(tracings.keys())
    if max_videos is not None:
        filenames = filenames[:max_videos]

    for fname in filenames:
        video_path = videos_dir / fname
        if not video_path.exists():
            continue

        frame_map = tracings[fname]
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            continue
        try:
            for frame_idx in sorted(frame_map.keys()):
                cap.set(cv2.CAP_PROP_POS_FRAMES, float(frame_idx))
                ok, frame = cap.read()
                if not ok:
                    continue
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) if frame.ndim == 3 else frame
                gray_u8 = gray.astype(np.uint8, copy=False)
                h, w = gray_u8.shape
                mask = rasterize_polygon(frame_map[frame_idx], height=h, width=w)
                samples.append(
                    EchoNetSample(filename=fname, frame=frame_idx, image=gray_u8, mask=mask)
                )
        finally:
            cap.release()

    return samples
