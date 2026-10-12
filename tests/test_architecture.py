"""The analysis core must never import Qt or VTK (CLAUDE.md rule 3)."""

import subprocess
import sys

CORE_MODULES = [
    "cardiosight.models",
    "cardiosight.pipeline",
    "cardiosight.io",
    "cardiosight.preprocess",
    "cardiosight.seg",
    "cardiosight.qc",
    "cardiosight.cardiac.contours",
    "cardiosight.cardiac.phases",
    "cardiosight.cardiac.simpson",
    "cardiosight.geometry",
    "cardiosight.report",
]
FORBIDDEN = ["PySide6", "PyQt5", "PyQt6", "vtk", "pyvista", "pyvistaqt"]


def test_core_imports_no_gui_libraries():
    # A fresh interpreter, so modules imported by other tests cannot hide a violation.
    code = (
        "import sys\n"
        + "".join(f"import {m}\n" for m in CORE_MODULES)
        + f"bad = [m for m in {FORBIDDEN!r} if m in sys.modules]\n"
        + "print(','.join(bad))\n"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "", f"GUI libraries imported by the core: {out.stdout.strip()}"
