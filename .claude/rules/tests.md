---
paths:
  - "tests/**"
---

# Test rules

- Use synthetic inputs with known answers: ellipses, half-ellipsoids, constant-diameter cylinders,
  sinusoidal area curves. State the analytic expected value in a comment.
- Never read from `data/` or `weights/` in unit tests.
- Mirror the package layout: tests for `cardiosight/cardiac/simpson.py` go in
  `tests/cardiac/test_simpson.py`.
- Do not mark a failing test as skipped or xfail to get a green run. The existing
  `xfail(strict=True)` markers on stubs are removed when the stub is implemented.
