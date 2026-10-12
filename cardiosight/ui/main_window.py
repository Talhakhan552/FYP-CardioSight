"""Main window. A minimal shell so `python -m cardiosight` opens a window from day one."""

from __future__ import annotations

import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QLabel, QMainWindow, QVBoxLayout, QWidget

from cardiosight import DISCLAIMER


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("CardioSight")
        central = QWidget(self)
        layout = QVBoxLayout(central)

        title = QLabel("Left ventricle analysis: load a study to begin")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        disclaimer = QLabel(DISCLAIMER)
        disclaimer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        disclaimer.setWordWrap(True)

        layout.addWidget(title)
        layout.addStretch(1)
        layout.addWidget(disclaimer)
        self.setCentralWidget(central)
        self.resize(1100, 720)


def run(argv: list[str] | None = None) -> int:
    app = QApplication(argv if argv is not None else sys.argv)
    window = MainWindow()
    window.show()
    return app.exec()
