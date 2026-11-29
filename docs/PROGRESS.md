# Progress

Updated with `/progress-log` in Claude Code. Used to prepare advisor meetings.

## Next tasks

Goal: close Milestone 3 (thin end-to-end spike) by 31 December 2026. "Done" means merged into
`main` through a pull request with green CI and one teammate's review. Work on a laptop that is
not pushed does not count. A missed deadline is logged below with its reason.

Everyone, this week: register for EchoNet-Dynamic individually (its terms require it), read
`docs/FEASIBILITY.md`, and use Python 3.11 for `.venv` (CI uses 3.11). Each task is a GitHub
issue in the "Milestone 3" milestone with full context; start from the issue.
Issues: Arslan #1, #5, #9 · Talha #2, #6, #10 · Umair #3, #7, #11 · Abdul Hadi #4, #8, #12 ·
team demo and first build #13.

Dependencies: Talha's 18 Dec evaluation uses Arslan's 4 Dec CAMUS loader. Umair's 18 Dec
pipeline needs Arslan's preprocessing and Talha's contours, phases and measurement (all 11 Dec);
`analyse_study` leaves `mesh` as `None` until Abdul Hadi's `fit_surface` (18 Dec) is merged. Umair's 31 Dec build needs Arslan's ONNX model (18 Dec).

| Due | Member | Task | Done when |
| --- | --- | --- | --- |
| Fri 4 Dec | Arslan Kamran | Confirm GPU access (O-11); download CAMUS `database_split`; `training/data_prep/camus.py` with the official split (D-13); `preprocess.Transform.to_image` (Talha needs it); settle O-01 | Unit tests on synthetic NIfTI files pass in CI; a local check script reads five real patients (both views, ED/ES, labels 0-3, spacing from the header) and the split has no patient in two subsets |
| Fri 4 Dec | Talha Khan | `cardiac.simpson`: `find_landmarks`, `disc_diameters`, `simpson_single_plane_ml`, `simpson_biplane_ml`; email for the HMC-QU videos (O-12) | The two xfail tests pass with their markers removed; one new test on a tilted ellipse |
| Fri 4 Dec | Muhammad Umair Ashraf | `io.load_dicom_loop`, `io.read_us_calibration`, `io.load_video_loop` | Tests on synthetic DICOMs built with pydicom (with and without an ultrasound region) and a generated `.avi`; video gives `calib=None` |
| Fri 4 Dec | Abdul Hadi Arshad | Email the Unberath authors for terms (O-06); download the model to `data/shape_model/unberath/`, extract the mean LV cavity to `weights/template_lv.npz` (both gitignored); `geometry.load_template`; register for EchoNet-Dynamic by 1 Dec (needed for 11 Dec) | Email sent (CC the team); a test on a synthetic mesh checks `TemplateModel` is in mm with base at z = 0 and apex on +z |
| Fri 11 Dec | Arslan Kamran | `preprocess.sector_mask`, `preprocess.prepare`; first compact U-Net run on CAMUS (university GPU, or Kaggle/Colab/laptop for CAMUS only, never EchoNet) | Round-trip test: a point mapped to network space and back moves less than 0.5 px; run logged under `runs/` with validation Dice |
| Fri 11 Dec | Talha Khan | `cardiac.contours.masks_to_traces`, `phases.cavity_area_curve`, `phases.detect_phases`; `measure_view`, `biplane`, `single_plane` | Tests on synthetic beating ellipses; uncalibrated input returns volumes `None` (rule 4) |
| Fri 11 Dec | Muhammad Umair Ashraf | `MainWindow` opens a DICOM or video loop and plays it | Manual check recorded in the PR with a screenshot; core still has no Qt imports |
| Fri 11 Dec | Abdul Hadi Arshad | `training/data_prep/echonet.py` (Arslan reviews); static PyVista render of the template inside the main window | Unit tests on a synthetic video and tracing CSV pass in CI; a local check reads five real videos; 3D widget lives in `ui/` only |
| Fri 18 Dec | Arslan Kamran | Export the U-Net to ONNX (settle O-08); `seg.Segmenter` on CPU | `Segmenter.predict` returns (T, 256, 256) masks; CPU time per frame reported |
| Fri 18 Dec | Talha Khan | `eval/measurement_gt.py`: LVEF from CAMUS ground-truth masks vs the `EF` in each `Info_*.cfg`, using the official notebook's rule (`docs/FEASIBILITY.md`); first version of `qc.flag_frames` | MAE reported on all 500 patients; O-03 closed if it reproduces the reference; `flag_frames` flags an area spike in a synthetic test |
| Fri 18 Dec | Muhammad Umair Ashraf | `pipeline.analyse_loop` and `analyse_study` with `app.AnalysisWorker` (pair with Arslan and Talha); use a fake segmenter returning ellipse masks until the ONNX model lands, and leave `mesh` as `None` until `fit_surface` lands | One loop runs end to end on a background thread and shows single-plane LVEF |
| Fri 18 Dec | Abdul Hadi Arshad | `geometry.fit_surface` on synthetic traces | Fitting traces sampled from a known surface recovers it within a stated tolerance |
| Thu 31 Dec | Whole team | Milestone 3 demo: load, trace, single-plane LVEF, static 3D; first PyInstaller build on a clean Windows machine (Umair) | Demo recorded for Dr. Minhas; build launches with no network access |

## Log

### 2026-11-29

- Done: Milestone 3 milestone and issues #1 to #13 created on GitHub with full context. Plan pull
  request #14 opened; Talha reviewed it. Accepted: `analyse_study` no longer waits for
  `fit_surface`, EchoNet registration moved to 1 Dec, shape-model paths named, current status
  updated. Not accepted, with the source: CAMUS gives every view 20 diameters and shares only the
  disc height (L_max / 20), so D-05 needs no exception. Waiting for re-review.
- Process: merge rule and review-reading rule added to `CLAUDE.md`; AI attribution turned off in
  `.claude/settings.json`.
- Needs action: merge #14; Talha to enable branch protection on `main` and make the repository
  private; Arslan to confirm GPU access (O-11). First deadlines: Friday 4 December.

### 2026-11-28

- Done: nothing merged since 12 October. All first tasks are still open and every pipeline stub
  still raises `NotImplementedError`. Milestone 1 ended in October without its data loaders or
  calibration, and Milestone 3 (due December) has not started.
- Data: CAMUS (500 patients, NIfTI release with half-sequence masks) and EchoNet-Dynamic
  (10,030 videos) are on Arslan's machine. The CAMUS NIfTI zip has no split files; the
  official 400/50/50 split is a separate download
  (D-13). Feasibility review: `docs/FEASIBILITY.md`.
- Plan: tasks above, reassigned with weekly deadlines through 31 December.
- Needs a decision: O-01 to O-12 still open (O-03 and O-06 now have evidence); the repository is still public.

### 2026-10-12

- Done: repository scaffold, shared data model (`cardiosight/models.py`), typed stubs for every
  pipeline step, architecture guard test, Claude Code setup (CLAUDE.md, rules, skills, settings).
- Needs a decision: open items O-01 to O-10 in `docs/DECISIONS.md`, to raise with Dr. Minhas.
