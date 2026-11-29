# CardioSight — project instructions for Claude Code

<!-- Maintainers: keep this file under 200 lines. Add a rule only when Claude repeats a mistake.
     Path-specific rules live in .claude/rules/, procedures in .claude/skills/. -->

## What this project is

- Final Year Project, Department of Computer Science, Forman Christian College University,
  Lahore. Advisor: Dr. Sidra Minhas. Runs September 2026 to May 2027. Team of four (see Ownership).
- An offline, CPU-only desktop application. The user loads apical four-chamber (A4C) and
  two-chamber (A2C) echocardiography loops. A quantised ONNX model traces the left ventricular
  endocardium on every frame. The app detects end-diastole (ED) and end-systole (ES), computes
  LVEF by Simpson's biplane method of discs, and fits a statistical shape model to the traces to
  show an animated 3D surface. The user can correct any boundary; every edit regenerates the
  results and is written to an audit log.
- It is a research prototype for education and technical evaluation. It is NOT for diagnosis or
  patient care. The contribution is engineering integration and its evaluation, not a new algorithm.
- Background and scope: read `docs/PROJECT_BRIEF.md` before answering scope or evaluation questions.
  Diagrams and data contracts: `docs/ARCHITECTURE.md`. Agreed and open decisions: `docs/DECISIONS.md`.

## Hard rules

1. Never add datasets, patient data, DICOM or video files, or model weights (`*.pt`, `*.pth`,
   `*.onnx`) to git. The EchoNet-Dynamic agreement forbids redistribution and any clinical use;
   CAMUS is CC BY-NC-SA 4.0 for non-commercial research. Data lives in `data/`, weights in
   `weights/`; both are gitignored. See `docs/DATA_AND_LICENSING.md`.
2. HMC-QU is held out. Never load it in training, model selection, threshold tuning or
   hyperparameter search. It is used once, for the final external test in Milestone 6.
3. The analysis core (every package under `cardiosight/` except `app/` and `ui/`) must never import
   PySide6, Qt, VTK or PyVista. `tests/test_architecture.py` enforces this.
4. All geometry is in millimetres. Convert pixel contours with the loop's `Calibration` before
   measuring; CAMUS pixels are anisotropic (0.3 mm by 0.15 mm). A loop without calibration (video
   input) yields LVEF only: volumes must be `None`, never pixel volumes labelled as mL.
5. `cardiosight/models.py` is the team's shared contract. Do not rename or retype its fields
   without asking. If a change is needed, propose it, then update `docs/ARCHITECTURE.md` and
   `docs/DECISIONS.md` in the same change.
6. The app makes no network calls at run time: no telemetry, downloads or update checks.
7. Never push. You may stage and commit locally; a team member reviews and pushes.
8. No clinical claims in UI text, reports, docstrings or docs. Say "measurement" and "research
   prototype", never "diagnosis". The disclaimer string is `cardiosight.DISCLAIMER`.

## Commands

- Create the environment: `python -m venv .venv`, activate it, then `pip install -e ".[dev]"`
- Run tests: `pytest -q`
- Lint and format: `ruff check . --fix` then `ruff format .`
- Run the app: `python -m cardiosight`
- Training environment (GPU server only): `pip install -r training/requirements.txt`
- Before saying a task is done, run `/verify`.

## Ownership

Ask before changing a package you were not asked to work on; mention which owner should review.

| Package or folder | Owner |
| --- | --- |
| `cardiosight/io/`, `cardiosight/report/`, `cardiosight/app/`, `cardiosight/ui/`, `packaging/` | Muhammad Umair Ashraf |
| `cardiosight/preprocess/`, `cardiosight/seg/`, `training/` | Arslan Kamran |
| `cardiosight/cardiac/`, `cardiosight/qc/`, `eval/` | Talha Khan |
| `cardiosight/geometry/`, the 3D view widget in `ui/` | Abdul Hadi Arshad |
| `cardiosight/models.py`, `cardiosight/pipeline.py` | Whole team |

## Code conventions

- Python 3.11. Type hints on every public function. Docstrings state units and array shapes,
  for example `points_mm: float64 (N, 2), image x/y in mm`.
- Core functions are pure: no global state, no printing (use `logging`), no file I/O except in `io/`
  and `report/`.
- Prefer vectorised NumPy. Recomputing measurements after one edit must stay within 200 ms on the
  reference machine.
- Keep the `NotImplementedError` stubs' signatures unless a change is agreed (rule 5).
- Tests use synthetic data with analytic answers (ellipses, half-ellipsoids). Never put real patient
  or dataset files in `tests/`.
- Ruff handles lint and formatting; line length 100.
- Commit messages: `<package>: <imperative summary>`, for example `cardiac: add disc diameter extraction`.

## How to work in this repo

- For changes that touch more than one package or `models.py`, plan first and list the files you
  will change before editing.
- Write the test first when implementing a stub, then the code, then run `/verify`.
- If a decision is not in `docs/DECISIONS.md`, ask instead of assuming, then record the answer there.
- After meaningful progress, run `/progress-log` so `docs/PROGRESS.md` is ready for advisor meetings.

## Issues, pull requests and reviews

- Every task is a GitHub issue. Start by reading it in full: `gh issue view N --comments`. Work on
  a branch named `<name>/N-short-title` cut from the latest `main`; one issue per branch.
- Start a fresh Claude Code chat for each issue or milestone. The issue, `docs/PROGRESS.md` and
  `docs/DECISIONS.md` carry the context; do not rely on an earlier chat.
- Merge rule: CI green plus one approval from a teammate other than the author (CODEOWNERS
  requests the reviewer); the author squash-merges and deletes the branch. Nobody pushes to `main`.
- Before reporting the state of a pull request, read every review and comment, not only the
  review status. A review left as a comment can still request changes:
  `gh pr view N --comments`, `gh api repos/{owner}/{repo}/pulls/N/reviews` and
  `gh api repos/{owner}/{repo}/pulls/N/comments` (inline comments).
- Check each review point against the code or the primary source before accepting or rejecting
  it. Reply point by point: what was fixed (with the commit), what was not and why, with a link.
- No AI attribution: no `Co-Authored-By` trailer in commits and no "Generated with" line in pull
  requests or issues. When squash-merging, delete any such line from the message.
- Be honest and strict: say what was not checked, never report unverified work as done, and flag
  a missed deadline instead of hiding it.

## Current status

- Milestone 1 (September to October 2026): repository scaffold, data model and stubs are in place.
- Milestone 3 (December 2026): thin end-to-end spike, due 31 December. Tasks are GitHub issues
  #1 to #13 in the "Milestone 3: end-to-end spike" milestone; plan and deadlines in `docs/PROGRESS.md`.
- The design diagrams are draft v0.1, awaiting the advisor's feedback; check the Open list in
  `docs/DECISIONS.md` before relying on any of its items.
- Each member's first task is listed at the top of `docs/PROGRESS.md`.
