# CardioSight

Offline, CPU-only desktop software that traces the left ventricle on apical four- and two-chamber
echocardiography loops, computes LVEF by Simpson's biplane method, and shows an animated 3D
surface for education and review. Every boundary can be corrected, and every correction is logged.

> **Research prototype.** CardioSight is for education and technical evaluation. It reports
> geometric measurements only and is not intended for diagnosis or patient care.

Final Year Project, Department of Computer Science, Forman Christian College University, Lahore
(2026 to 2027). Advisor: Dr. Sidra Minhas. Team: Arslan Kamran, Abdul Hadi Arshad, Talha Khan,
Muhammad Umair Ashraf.

## Quick start

```
python -m venv .venv
.venv\Scripts\activate            (Windows)   or   source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
python -m cardiosight
```

## Repository layout

| Path | Contents |
| --- | --- |
| `cardiosight/` | The application: analysis core packages, `app/`, `ui/`, `models.py`, `pipeline.py` |
| `training/` | Model training and export, run on the GPU server |
| `eval/` | Command-line evaluation and benchmarks on the reference machine |
| `packaging/` | PyInstaller build for the desktop installer |
| `tests/` | Unit tests with synthetic data |
| `docs/` | Project brief, architecture, decisions, data rules, progress |
| `.github/` | CI: ruff and pytest on every pull request |
| `.claude/`, `CLAUDE.md` | Claude Code configuration, see `docs/CLAUDE_CODE_SETUP.md` |

## Data

Datasets and weights are never committed. See `docs/DATA_AND_LICENSING.md` for the terms and the
expected local layout under `data/` and `weights/`.

## Licence

To be decided (open decision O-07 in `docs/DECISIONS.md`).
