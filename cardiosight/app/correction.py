"""The only component that changes a Study after analysis (Diagram 4)."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from cardiosight.models import View


class CorrectionManager:
    """Applies boundary edits: pin phases, update the trace, recompute, refit, audit."""

    def apply_edit(self, view: View, frame: int, control_pts: NDArray[np.float64]) -> None:
        """Replace one frame's boundary with the edited spline and regenerate results.

        Order: pin ED/ES -> update FrameTrace (origin="edited") -> if the frame is ED or ES,
        recompute volumes -> refit that phase of the surface -> append an AuditEntry ->
        emit results_changed.
        """
        raise NotImplementedError
