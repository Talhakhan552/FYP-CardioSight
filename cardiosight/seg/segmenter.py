"""ONNX Runtime wrapper. onnxruntime is imported lazily so the core imports fast in tests."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from numpy.typing import NDArray


class Segmenter:
    """Runs the exported segmentation model with the CPUExecutionProvider only."""

    def __init__(self, model_path: Path, threads: int | None = None) -> None:
        self.model_path = model_path
        self.threads = threads
        self._session = None  # created on first use

    def predict(self, x: NDArray[np.float32], batch_size: int = 16) -> NDArray[np.uint8]:
        """Segment float32 (T, 1, S, S) input; return uint8 (T, S, S) masks, 1 = LV cavity."""
        raise NotImplementedError
