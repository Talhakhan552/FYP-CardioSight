# CardioSight project brief

Condensed from the revised FYP proposal (October 2026). The proposal itself is the authority;
update this file when it changes.

## Problem

LVEF is measured by tracing the left ventricular endocardium at end-diastole and end-systole in
the A4C and A2C views and applying Simpson's biplane method of discs. Manual tracing is slow and
reader-dependent; visual estimation varies widely between readers. Automated systems trace
accurately but are packaged for institutions with DICOM routing, PACS and a purchase budget, or
need a GPU. CardioSight targets that deployment gap, not the accuracy gap.

## What we build

An offline, CPU-only desktop application:

1. A quantised lightweight network segments the LV endocardium on every frame.
2. Automatic quality flags point the reader to frames that need review.
3. ED and ES are detected from the cavity-area curve; the reader can override them.
4. LVEF is computed by Simpson's biplane method (20 discs), with a single-plane fallback.
5. A statistical shape model is fitted to the traces with closed-form linear algebra, giving an
   animated 3D surface for education and review. Observed and interpolated walls are shown
   differently, and the mesh is never used to report a volume.
6. Every boundary correction regenerates the results and is written to an audit log.

## Intended use and scope

- Research prototype for education and technical evaluation. Not for diagnosis or patient care.
- Adult transthoracic A4C and A2C loops. The user confirms which loop is which view.
- DICOM input gives volumes and LVEF; video input gives LVEF only unless calibrated manually.
- Clinical deployment is future work: it needs prospective validation on locally acquired data
  under ethics approval and registration under Pakistan's Medical Devices Rules, 2017.

## Datasets and their roles

| Dataset | Role | Key facts |
| --- | --- | --- |
| EchoNet-Dynamic | Pre-training only | 10,030 A4C videos at 112 x 112; tracings at ED and ES; research-use-only licence |
| CAMUS | Fine-tuning and biplane evaluation | 500 patients, A4C and A2C, GE Vivid E95, single centre; reference LVEF; official 400/50/50 patient split (`database_split`) |
| HMC-QU | Held-out external test, used once | 109 A4C recordings with whole-LV-wall masks, one cycle, 224 x 224, Philips and GE; no A2C masks, no EF labels |

HMC-QU can test A4C boundary accuracy and phase detection on an unseen institution and
population (acute myocardial infarction). It cannot test biplane LVEF.

## Research questions

1. Can a quantised lightweight model on a commodity CPU produce biplane LVEF within the CAMUS
   inter-observer variability, and does A4C boundary accuracy hold on HMC-QU without fine-tuning?
2. How much does INT8 quantisation change LVEF, not only Dice, compared with FP32?
3. How much does correcting automatically flagged frames reduce the remaining LVEF error?
4. How much surface error does the closed-form fit add in walls neither view observes?

## Evaluation and acceptance targets

Targets marked proposed are awaiting the advisor's confirmation (open decision O-04).

| Component | Data | Metrics | Target |
| --- | --- | --- | --- |
| Measurement module | CAMUS ground-truth masks | LVEF vs CAMUS reference | MAE <= 2 EF points (proposed) |
| Segmentation, internal | CAMUS test split, by image quality | Dice, mean distance, Hausdorff at ED/ES | Within CAMUS inter-observer variability (good and medium quality) |
| LVEF end to end | CAMUS test split (50 patients) | MAE, bias, 95% limits of agreement, ICC, category agreement (<= 40, 41 to 49, >= 50) | Within CAMUS inter-observer LVEF variability |
| Quantisation | CAMUS | INT8 minus FP32 change in Dice and LVEF | Mean absolute LVEF change <= 1 point (proposed) |
| Segmentation, external | HMC-QU A4C | Dice, Hausdorff | Reported with 95% CI, no target |
| Phase detection | EchoNet-Dynamic, HMC-QU | Frame error vs reference ED/ES | Median <= 2 frames (proposed) |
| Human-in-the-loop | CAMUS oracle correction; 3 to 5 clinicians or trainees | LVEF error before/after correcting flagged frames; time to final LVEF; SUS | SUS >= 68 (proposed) |
| 3D fit | Held-out 3D meshes | Surface distance in observed vs interpolated walls | Reported |
| Performance | Reference machine | Full analysis time; recompute after edit; memory; installer size | <= 30 s; <= 200 ms (proposed) |
| Offline operation | Reference machine | Outbound connections during a session | Zero |

## Milestones (September 2026 to May 2027)

1. Requirements, data ingestion, calibration (Sep to Oct): reference machine, licences, IRB,
   clinician needs assessment, preprocessing with fixed splits.
2. Segmentation training and edge optimisation (Oct to Jan): six runs, comparison, ONNX, INT8.
3. Thin end-to-end integration spike (Nov to Dec): load, trace, single-plane EF, static 3D,
   measurement validated on ground-truth masks, first PyInstaller build on a clean machine.
4. Biplane measurement and 3D geometry (Jan to Mar).
5. Interactive interface and reporting (Jan to Apr).
6. Validation, documentation and delivery (Apr to May): HMC-QU test, profiling, usability study.

## Team

Arslan Kamran (coordinator, ML), Talha Khan (measurement and evaluation), Abdul Hadi Arshad
(3D geometry and visualisation), Muhammad Umair Ashraf (application, packaging, documentation).
Advisor: Dr. Sidra Minhas.
