"""Static 3D left ventricle surface widget using PyVista inside Qt."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class Mesh3DView(QWidget):
    """Displays a static LV template or fitted mesh. All VTK/PyVista imports stay in ``ui/``."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._plotter = None

        try:
            from pyvistaqt import QtInteractor

            self._plotter = QtInteractor(self)
            self._plotter.set_background("#11161d")
            self._layout.addWidget(self._plotter.interactor)
        except Exception:
            fallback = QLabel("3D view unavailable (install pyvista and pyvistaqt).")
            fallback.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self._layout.addWidget(fallback)

    def show_mesh(
        self,
        vertices: NDArray[np.float64],
        faces: NDArray[np.int64],
        observed: NDArray[np.bool_] | None = None,
    ) -> None:
        """Render a triangle mesh ``vertices (V, 3)`` in mm and ``faces (F, 3)``."""
        if self._plotter is None:
            return

        import pyvista as pv

        verts = np.asarray(vertices, dtype=np.float64)
        tris = np.asarray(faces, dtype=np.int64)
        pv_faces = np.hstack([np.full((len(tris), 1), 3, dtype=np.int64), tris]).ravel()
        mesh = pv.PolyData(verts, pv_faces)

        self._plotter.clear()
        if observed is not None and len(observed) == len(verts):
            mesh.point_data["observed"] = np.asarray(observed, dtype=np.uint8)
            self._plotter.add_mesh(
                mesh,
                scalars="observed",
                cmap=["#5b6c7d", "#2ca58d"],
                show_scalar_bar=False,
                smooth_shading=True,
                opacity=0.9,
            )
        else:
            self._plotter.add_mesh(
                mesh,
                color="#2ca58d",
                smooth_shading=True,
                opacity=0.9,
            )
        self._plotter.add_axes()
        self._plotter.reset_camera()
        self._plotter.render()
