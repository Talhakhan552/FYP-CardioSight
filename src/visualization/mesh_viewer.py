# src/visualization/mesh_viewer.py
# WHY: Deforms a 3D heart shape using simple linear algebra to run on CPU without a GPU.

import numpy as np


class LV3DTemplateWarper:
    def __init__(self, num_points: int = 500):
        self.num_points = num_points
        self.base_vertices = self._generate_ellipsoid_prior()

    def _generate_ellipsoid_prior(self) -> np.ndarray:
        u = np.linspace(0, 2 * np.pi, 25)
        v = np.linspace(0, np.pi, 20)
        x = 20 * np.outer(np.cos(u), np.sin(v)).flatten()
        y = 20 * np.outer(np.sin(u), np.sin(v)).flatten()
        z = 50 * np.outer(np.ones(np.size(u)), np.cos(v)).flatten()
        return np.column_stack((x, y, z))

    def warp_template(self, a4c_diameters: np.ndarray, a2c_diameters: np.ndarray = None) -> np.ndarray:
        warped_vertices = self.base_vertices.copy()
        scale_x = np.mean(a4c_diameters) if len(a4c_diameters) > 0 else 1.0
        scale_y = np.mean(
            a2c_diameters) if a2c_diameters is not None else scale_x

        warped_vertices[:, 0] *= (scale_x / 20.0)
        warped_vertices[:, 1] *= (scale_y / 20.0)
        return warped_vertices
