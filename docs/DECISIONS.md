# Decisions

One line per decision. Agreed items are binding until changed here. Open items need the advisor
or the team; Claude Code asks instead of assuming when a task depends on one.

## Agreed

| ID | Decision | Source |
| --- | --- | --- |
| D-01 | Offline, CPU-only application; ONNX Runtime with the CPUExecutionProvider only | Revised proposal |
| D-02 | Python 3.11, PySide6, VTK through PyVista/pyvistaqt, ReportLab, PyInstaller one-folder build | Revised proposal |
| D-03 | Layered architecture; the analysis core never imports Qt or VTK | Design diagrams v0.1 |
| D-04 | A correction pins ED/ES and re-enters at measurement; phase detection reruns only on request | Revised proposal |
| D-05 | 20 discs; warn when A4C and A2C lengths differ by more than 10% (initial tolerance) | Revised proposal |
| D-06 | EchoNet-Dynamic pre-training, CAMUS fine-tuning and evaluation, HMC-QU held out | Revised proposal |
| D-07 | Uncalibrated (video) loops give LVEF only; volumes are None, contours stay in pixels | Revised proposal |
| D-08 | MobileSAM is out of the core model comparison; possible stretch goal as a correction assistant | Revised proposal |
| D-09 | `opencv-python-headless` instead of `opencv-python`, to avoid Qt plugin clashes with PySide6 | Repository setup |
| D-10 | Audit log stored as JSON Lines, one file per study (proposed, confirm with the team) | Design diagrams v0.1 |
| D-11 | Repository layout: flat `cardiosight/` package plus `training/`, `eval/`, `packaging/`, `tests/`, `docs/`; replaces the initial `src/` skeleton (bd20abe) | Repository setup |
| D-12 | GitHub Actions CI runs `ruff check`, `ruff format --check` and `pytest` on Python 3.11 for every pull request | Repository setup |
| D-13 | CAMUS uses the official `database_split` (400 training / 50 validation / 50 test patients), not the paper's 10 folds, which are not published; see `docs/FEASIBILITY.md` | CAMUS site, checked 2026-11-28 |

## Open

| ID | Question | Who decides |
| --- | --- | --- |
| O-01 | Network input size 256 x 256 for all three candidate models? | Advisor and Arslan |
| O-02 | Windows 10 and 11 (64-bit) as the only installer target? | Advisor |
| O-03 | Biplane long-axis rule. Evidence: the official CAMUS code samples 20 diameters per view along each view's own long axis, then uses one disc height for both views, the longest of the four (A4C/A2C x ED/ES) lengths / 20, after isotropic resampling; volumes rounded to mL. Proposed: `simpson_biplane_ml` uses height = max(length_a, length_b) / 20 with 20 discs per view; the app passes each phase's two lengths; `eval/measurement_gt.py` passes the longest of all four as both lengths, which reproduces CAMUS exactly. Close once it reproduces the `Info_*.cfg` EF | Talha, checked against CAMUS |
| O-04 | Acceptance targets: GT-mask LVEF <= 2 points, INT8 change <= 1 point, 200 ms recompute, 30 s analysis | Advisor |
| O-05 | Decoder plugins for compressed DICOM transfer syntaxes; check each plugin's licence before bundling | Umair |
| O-06 | Shape model. Unberath (2015) is downloadable and has a 10-phase LV cavity, but states no licence: email the authors. Only the mean LV cavity surface is needed (radius-field fit), but it ships in the installer. Prototype with the Unberath mean shape locally, never committed; fallback to ship: the mean LV cavity of the CC BY Rodero et al. meshes | Abdul Hadi |
| O-07 | Licence for this repository's code, compatible with the dataset terms for any released weights | Team and advisor |
| O-08 | ONNX opset version and quantisation format (static INT8, QDQ) | Arslan |
| O-09 | Reference machine specification (CPU, cores, RAM, integrated GPU, OS) | Team |
| O-10 | Intended use of the 3D view: education and review aid only, or also patient communication? | Advisor |
| O-11 | Training GPU: is the university server available? If not, uploading EchoNet-Dynamic to Kaggle or Colab may breach its licence; ask Stanford AIMI in writing first | Arslan and advisor |
| O-12 | HMC-QU: Kaggle holds only the masks; the videos need an email to the authors or the Academic Torrents copy. Request them now so they are ready for Milestone 6 | Talha |
