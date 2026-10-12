# Progress

Updated with `/progress-log` in Claude Code. Used to prepare advisor meetings.

## Next tasks

| Member | Task | Done when |
| --- | --- | --- |
| Muhammad Umair Ashraf | `io.load_dicom_loop` with ultrasound region calibration; open a loop in the main window | A DICOM loop opens, its frames display, and mm per pixel is printed |
| Arslan Kamran | CAMUS (published folds) and EchoNet-Dynamic loaders in `training/data_prep/` | A test reads five patients and checks frame shapes and spacing |
| Talha Khan | `cardiac.simpson`: landmarks, disc diameters, biplane volume | The two xfail tests in `tests/cardiac/test_simpson.py` pass and their markers are removed |
| Abdul Hadi Arshad | `geometry.load_template`: extract the Unberath LV surface; static PyVista render | The mean shape renders and radii are returned at 20 heights |

## Log

### 2026-10-12

- Done: repository scaffold, shared data model (`cardiosight/models.py`), typed stubs for every
  pipeline step, architecture guard test, Claude Code setup (CLAUDE.md, rules, skills, settings).
- Needs a decision: open items O-01 to O-10 in `docs/DECISIONS.md`, to raise with Dr. Minhas.
