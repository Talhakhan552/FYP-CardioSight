---
name: verify
description: Run CardioSight's checks (ruff lint, ruff format check, pytest) and report the results. Use before committing, after implementing a change, or when asked to check or verify the code.
allowed-tools: Bash(ruff check *) Bash(ruff format *) Bash(pytest *) Bash(python -m pytest *)
---

Run these from the repository root, in order, and keep going even if one fails:

1. `ruff check .`
2. `ruff format --check .`
3. `pytest -q`

Report a short summary: pass or fail for each step, then each failure with file, line and the
first relevant error line.

- Fix failures that belong to the current task, then run the checks again.
- For failures outside the current task, report them and name the package owner from CLAUDE.md;
  do not fix them unasked.
- Never make a check pass by deleting a test, adding skip or xfail markers, or loosening a
  tolerance without saying so.
- An `xfail(strict=True)` test that now passes (XPASS) means a stub was implemented: remove its
  marker as part of the current task.
