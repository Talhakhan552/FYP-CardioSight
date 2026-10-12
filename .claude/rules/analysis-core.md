---
paths:
  - "cardiosight/{io,preprocess,seg,qc,cardiac,geometry,report}/**/*.py"
  - "cardiosight/models.py"
  - "cardiosight/pipeline.py"
---

# Analysis core rules

The core runs without any GUI and is reused by the command-line evaluator. Follow the data
contract of each pipeline step (full table in `docs/ARCHITECTURE.md`):

| Step | Function | Output |
| --- | --- | --- |
| 1 Ingest | `io.load_dicom_loop`, `io.load_video_loop` | `Loop` with frames uint8 (T, H, W), fps, `calib` or None |
| 2 Preprocess | `preprocess.prepare` | float32 (T, 1, 256, 256) and a `Transform` back to image space |
| 3 Segment | `seg.Segmenter.predict` | uint8 masks (T, 256, 256) |
| 4 Contours | `cardiac.contours.masks_to_traces` | `list[FrameTrace]`, points in mm |
| 5 Flags | `qc.flag_frames` | same traces with `flag` set where review is needed |
| 6 Phases | `cardiac.phases.detect_phases` | `PhaseSelection` |
| 7 Discs | `cardiac.simpson.measure_view` | `ViewMeasurement` |
| 8 Volumes | `cardiac.simpson.biplane` or `single_plane` | `BiplaneResult` |
| 9 Surface | `geometry.fit_surface` | `SurfaceMesh` |

## io

- DICOM ultrasound calibration comes from the Sequence of Ultrasound Regions (0018,6011):
  Physical Delta X and Y (0018,602C and 0018,602E), normally in centimetres, so multiply by 10.
  Check the Physical Units X and Y Direction codes before converting (DICOM PS3.3, section C.8.5.5).
  Do not use the Pixel Spacing attribute for ultrasound.
- Compressed multi-frame DICOM needs a pixel-data decoder plugin; see open decision O-05.
- Never copy patient-identifying DICOM attributes into `Loop`, logs or reports.

## preprocess and seg

- Mask everything outside the ultrasound sector, which removes burned-in text and ECG traces.
- Keep the exact inverse transform so contours map back to original pixels before mm conversion.
- ONNX Runtime uses `CPUExecutionProvider` only. Import `onnxruntime` inside the function or
  class that needs it, not at module top level.

## cardiac and qc

- `N_DISCS = 20`. Landmarks are the apex and the two mitral annular hinge points.
- Warn (add to `BiplaneResult.warnings`) when A4C and A2C lengths differ by more than 10%.
- A pinned `PhaseSelection` is never changed by automatic detection; only an explicit
  user request reruns detection.
- Quality flags are hints for review, never silent corrections.

## geometry

- The 3D surface is an education and review aid. Fit it with the closed-form radius-field method;
  do not fit shape-model modes. Mark vertices near the measured planes in `SurfaceMesh.observed`.
- Never report a volume computed from the mesh as a clinical number.
