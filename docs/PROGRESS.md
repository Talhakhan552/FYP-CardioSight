# Progress

Updated with `/progress-log` in Claude Code. Used to prepare advisor meetings.

## Next tasks

Goal: close Milestone 3 (thin end-to-end spike) by 31 December 2026. "Done" means merged into
`main` through a pull request with green CI and one teammate's review. Work on a laptop that is
not pushed does not count. A missed deadline is logged below with its reason.

Everyone, this week: register for EchoNet-Dynamic individually (its terms require it) and
read `docs/FEASIBILITY.md`.

| Due | Member | Task | Done when |
| --- | --- | --- | --- |
| Fri 4 Dec | Arslan Kamran | Confirm GPU access (O-11); download CAMUS `database_split`; `training/data_prep/camus.py` with the official split (D-13); settle O-01 | A test reads five CAMUS patients (both views, ED/ES, masks with labels 0-3, spacing from the NIfTI header) and checks no patient is in two subsets |
| Fri 4 Dec | Talha Khan | `cardiac.simpson`: `find_landmarks`, `disc_diameters`, `simpson_single_plane_ml`, `simpson_biplane_ml`; email for the HMC-QU videos (O-12) | The two xfail tests pass with their markers removed; one new test on a tilted ellipse |
| Fri 4 Dec | Muhammad Umair Ashraf | `io.load_dicom_loop`, `io.read_us_calibration`, `io.load_video_loop` | Tests on synthetic DICOMs built with pydicom (with and without an ultrasound region) and a generated `.avi`; video gives `calib=None` |
| Fri 4 Dec | Abdul Hadi Arshad | Email the Unberath authors for terms (O-06); download the model, find the LV cavity mesh; `geometry.load_template` | Email sent (CC the team); mean shape loads and radii are returned at 20 heights |
| Fri 11 Dec | Arslan Kamran | `preprocess.sector_mask`, `preprocess.prepare`, `Transform.to_image`; first compact U-Net run on CAMUS | Round-trip test: a point mapped to network space and back moves less than 0.5 px; run logged under `runs/` |
| Fri 11 Dec | Talha Khan | `cardiac.contours.masks_to_traces`, `phases.cavity_area_curve`, `phases.detect_phases`; `measure_view`, `biplane`, `single_plane` | Tests on synthetic beating ellipses; uncalibrated input returns volumes `None` (rule 4) |
| Fri 11 Dec | Muhammad Umair Ashraf | `MainWindow` opens a DICOM or video loop and plays it | Manual check recorded in the PR with a screenshot; core still has no Qt imports |
| Fri 11 Dec | Abdul Hadi Arshad | `training/data_prep/echonet.py` (Arslan reviews); static PyVista render of the template inside the main window | A test reads five EchoNet videos with their ED/ES tracings; 3D widget lives in `ui/` only |
| Fri 18 Dec | Arslan Kamran | Export the U-Net to ONNX (settle O-08); `seg.Segmenter` on CPU | `Segmenter.predict` returns (T, 256, 256) masks; CPU time per frame reported |
| Fri 18 Dec | Talha Khan | `eval/measurement_gt.py`: LVEF from CAMUS ground-truth masks vs the `EF` in each `Info_*.cfg`, using the official notebook's rule (`docs/FEASIBILITY.md`) | MAE reported on all 500 patients; O-03 closed if it reproduces the reference |
| Fri 18 Dec | Muhammad Umair Ashraf | `pipeline.analyse_loop` and `analyse_study` with `app.AnalysisWorker` (pair with Arslan and Talha) | One loop runs end to end on a background thread and shows single-plane LVEF |
| Fri 18 Dec | Abdul Hadi Arshad | `geometry.fit_surface` on synthetic traces | Fitting traces sampled from a known surface recovers it within a stated tolerance |
| Thu 31 Dec | Whole team | Milestone 3 demo: load, trace, single-plane LVEF, static 3D; first PyInstaller build on a clean Windows machine (Umair) | Demo recorded for Dr. Minhas; build launches with no network access |

## Log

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
