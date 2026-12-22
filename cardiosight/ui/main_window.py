"""Main window: opens and plays DICOM or video loops alongside the static 3D view."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSlider,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from cardiosight import DISCLAIMER
from cardiosight.io import load_dicom_loop, load_video_loop
from cardiosight.models import Loop, View
from cardiosight.ui.mesh_view import Mesh3DView


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("CardioSight")
        self._loop: Loop | None = None
        self._frame_idx = 0

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._advance_frame)

        central = QWidget(self)
        root = QVBoxLayout(central)

        # Top toolbar
        controls = QHBoxLayout()
        self._open_btn = QPushButton("Open DICOM / Video")
        self._open_btn.clicked.connect(self._open_file)
        self._play_btn = QPushButton("Play")
        self._play_btn.setEnabled(False)
        self._play_btn.clicked.connect(self._toggle_play)
        self._status = QLabel("Load an A4C or A2C loop to begin")
        controls.addWidget(self._open_btn)
        controls.addWidget(self._play_btn)
        controls.addWidget(self._status, stretch=1)
        root.addLayout(controls)

        # Main split: 2D loop viewer on the left, 3D surface view on the right
        splitter = QSplitter(Qt.Orientation.Horizontal)
        self._image_label = QLabel("No loop loaded")
        self._image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._image_label.setMinimumSize(480, 360)
        self._image_label.setStyleSheet("background-color: #0b0e13; color: #b8c2cc;")

        self._mesh_view = Mesh3DView(self)
        splitter.addWidget(self._image_label)
        splitter.addWidget(self._mesh_view)
        splitter.setSizes([640, 420])
        root.addWidget(splitter, stretch=1)

        # Frame scrubber
        self._slider = QSlider(Qt.Orientation.Horizontal)
        self._slider.setEnabled(False)
        self._slider.valueChanged.connect(self._on_slider_changed)
        root.addWidget(self._slider)

        # Required research-prototype disclaimer
        disclaimer = QLabel(DISCLAIMER)
        disclaimer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        disclaimer.setWordWrap(True)
        root.addWidget(disclaimer)

        self.setCentralWidget(central)
        self.resize(1100, 720)

    def load_loop(self, loop: Loop) -> None:
        """Display a loaded ``Loop`` and enable playback controls."""
        self._timer.stop()
        self._loop = loop
        self._frame_idx = 0

        self._slider.blockSignals(True)
        self._slider.setRange(0, max(0, loop.n_frames - 1))
        self._slider.setValue(0)
        self._slider.blockSignals(False)
        self._slider.setEnabled(loop.n_frames > 1)
        self._play_btn.setEnabled(loop.n_frames > 1)
        self._play_btn.setText("Play")

        if loop.calib is not None:
            cal_text = f"{loop.calib.mm_per_px_x:.3f} x {loop.calib.mm_per_px_y:.3f} mm/px"
        else:
            cal_text = "uncalibrated (LVEF only)"
        self._status.setText(
            f"{loop.view.value} · {loop.n_frames} frames · {loop.fps:.1f} fps · {cal_text}"
        )
        self._show_frame(0)

    def _open_file(self) -> None:
        file_str, _ = QFileDialog.getOpenFileName(
            self,
            "Open echocardiography loop",
            "",
            "Echo files (*.dcm *.avi *.mp4 *.mov);;All files (*)",
        )
        if not file_str:
            return
        path = Path(file_str)
        try:
            if path.suffix.lower() == ".dcm":
                loop = load_dicom_loop(path, View.A4C)
            else:
                loop = load_video_loop(path, View.A4C)
        except Exception as exc:
            QMessageBox.warning(self, "Could not load file", str(exc))
            return
        self.load_loop(loop)

    def _toggle_play(self) -> None:
        if self._loop is None or self._loop.n_frames <= 1:
            return
        if self._timer.isActive():
            self._timer.stop()
            self._play_btn.setText("Play")
        else:
            interval_ms = max(16, int(round(1000.0 / max(self._loop.fps, 1.0))))
            self._timer.start(interval_ms)
            self._play_btn.setText("Pause")

    def _advance_frame(self) -> None:
        if self._loop is None:
            return
        self._frame_idx = (self._frame_idx + 1) % self._loop.n_frames
        self._slider.blockSignals(True)
        self._slider.setValue(self._frame_idx)
        self._slider.blockSignals(False)
        self._show_frame(self._frame_idx)

    def _on_slider_changed(self, value: int) -> None:
        self._frame_idx = value
        self._show_frame(value)

    def _show_frame(self, idx: int) -> None:
        if self._loop is None:
            return
        frame = np.ascontiguousarray(self._loop.frames[idx])
        h, w = frame.shape
        qimg = QImage(frame.data, w, h, w, QImage.Format.Format_Grayscale8).copy()
        pixmap = QPixmap.fromImage(qimg).scaled(
            self._image_label.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self._image_label.setPixmap(pixmap)


def run(argv: list[str] | None = None) -> int:
    app = QApplication(argv if argv is not None else sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()
