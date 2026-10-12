---
paths:
  - "cardiosight/app/**/*.py"
  - "cardiosight/ui/**/*.py"
  - "cardiosight/__main__.py"
---

# Application and interface rules

- Long work (loading, segmentation, fitting) runs on a background worker (`app.worker`) and
  reports back through Qt signals. Never block the GUI thread.
- The interface calls the application layer only; it never calls analysis-core functions directly.
- `app.correction.CorrectionManager` is the only component that changes a `Study` after analysis.
  Every change creates an `AuditEntry` and is appended through `app.audit.AuditLog`.
- An edit pins the ED and ES frames before measurements are recomputed (docs/DECISIONS.md, D-04).
- `cardiosight.DISCLAIMER` must be visible in the main window and in every exported report.
- The 3D view uses `pyvistaqt.QtInteractor`. If OpenGL is unavailable on the machine, fall back to a
  static rendered image instead of crashing.
- Interface text uses "measurement", never "diagnosis".
