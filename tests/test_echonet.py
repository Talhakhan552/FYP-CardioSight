"""Unit tests for EchoNet-Dynamic tracing-to-mask conversion using synthetic data."""

import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from training.data_prep.echonet import (  # noqa: E402
    load_echonet_samples,
    load_volume_tracings,
    rasterize_polygon,
)


def _write_synthetic_video(path: Path, n_frames: int = 5, size: int = 112) -> None:
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 25.0, (size, size))
    for i in range(n_frames):
        writer.write(np.full((size, size, 3), 20 + i * 10, dtype=np.uint8))
    writer.release()


def _write_synthetic_csv(path: Path, filename: str, frame: int = 2) -> None:
    # Rectangle spanning x in [30, 70], y in [20, 80] -> area ~= 41 * 61 = 2501 px.
    rows = [
        (filename, 30.0, 20.0, 70.0, 20.0, frame),
        (filename, 30.0, 50.0, 70.0, 50.0, frame),
        (filename, 30.0, 80.0, 70.0, 80.0, frame),
    ]
    lines = ["FileName,X1,Y1,X2,Y2,Frame"]
    lines.extend(f"{fn},{x1},{y1},{x2},{y2},{fr}" for fn, x1, y1, x2, y2, fr in rows)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_load_volume_tracings_and_rasterize(tmp_path: Path) -> None:
    csv_path = tmp_path / "VolumeTracings.csv"
    _write_synthetic_csv(csv_path, "syn.avi", frame=2)

    tracings = load_volume_tracings(csv_path)
    assert "syn.avi" in tracings
    assert 2 in tracings["syn.avi"]

    mask = rasterize_polygon(tracings["syn.avi"][2], height=112, width=112)
    assert mask.shape == (112, 112)
    assert mask.dtype == np.uint8
    assert set(np.unique(mask)).issubset({0, 1})
    assert mask[50, 50] == 1  # interior
    assert mask[5, 5] == 0  # background


def test_load_echonet_samples(tmp_path: Path) -> None:
    videos_dir = tmp_path / "Videos"
    videos_dir.mkdir()
    _write_synthetic_video(videos_dir / "syn.avi", n_frames=5, size=112)

    csv_path = tmp_path / "VolumeTracings.csv"
    _write_synthetic_csv(csv_path, "syn.avi", frame=2)

    samples = load_echonet_samples(videos_dir, csv_path)
    assert len(samples) == 1
    sample = samples[0]
    assert sample.filename == "syn.avi"
    assert sample.frame == 2
    assert sample.image.shape == (112, 112)
    assert sample.mask.shape == (112, 112)
    assert int(sample.mask.sum()) > 2000
