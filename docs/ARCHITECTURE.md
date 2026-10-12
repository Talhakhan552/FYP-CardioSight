# CardioSight architecture

Text versions of the design diagrams (draft v0.1, awaiting the advisor's feedback). GitHub renders
the Mermaid blocks. When a diagram changes, update it here in the same commit as the code.

## 1. Layers

Dependencies point downward only. The analysis core never imports Qt, so it is unit-tested with
pytest and reused by the command-line evaluator.

```mermaid
flowchart TB
    UI["Interface · cardiosight/ui<br/>MainWindow, LoopViewer, ContourEditor, ResultsPanel, Mesh3DView"]
    APP["Application · cardiosight/app<br/>StudySession, AnalysisWorker, CorrectionManager, AuditLog"]
    CORE["Analysis core · cardiosight/*<br/>io, preprocess, seg, qc, cardiac, geometry, report, pipeline, models"]
    LIB["Libraries<br/>PySide6, ONNX Runtime, pydicom, OpenCV, NumPy, SciPy, VTK/PyVista, ReportLab"]
    UI --> APP --> CORE --> LIB
```

## 2. Analysis pipeline and data contracts

Steps 1 to 7 run once per view; step 8 joins the two views.

```mermaid
flowchart LR
    S1[1 Ingest] --> S2[2 Preprocess] --> S3[3 Segment] --> S4[4 Contours]
    S4 --> S5[5 Flag frames] --> S6[6 Detect ED/ES] --> S7[7 Landmarks and discs]
    S7 --> S8[8 Biplane volumes] --> S9[9 Fit template] --> S10[10 Present]
    S10 -. user correction, phases pinned .-> S7
```

| Step | Function | Input | Output |
| --- | --- | --- | --- |
| 1 | `io.load_dicom_loop`, `io.load_video_loop` | file path, `View` | `Loop`: frames uint8 (T, H, W), fps, `calib` or None |
| 2 | `preprocess.prepare` | `Loop` | float32 (T, 1, 256, 256) in [0, 1], `Transform` |
| 3 | `seg.Segmenter.predict` | float32 (T, 1, S, S) | uint8 masks (T, S, S) |
| 4 | `cardiac.contours.masks_to_traces` | masks, `Transform`, `Calibration` | `list[FrameTrace]` in mm |
| 5 | `qc.flag_frames` | `list[FrameTrace]` | same list with `flag` set |
| 6 | `cardiac.phases.detect_phases` | area curve float64 (T,), fps | `PhaseSelection` |
| 7 | `cardiac.simpson.measure_view` | `Loop` | `ViewMeasurement` |
| 8 | `cardiac.simpson.biplane` / `single_plane` | `ViewMeasurement` x 2 or x 1 | `BiplaneResult` |
| 9 | `geometry.fit_surface` | `Study`, `TemplateModel` | `SurfaceMesh` |
| 10 | `app` and `ui` | `Study` | screen, PDF report, audit log |

`pipeline.analyse_loop` chains steps 2 to 7; `pipeline.analyse_study` adds steps 8 and 9.

## 3. Boundary correction

```mermaid
sequenceDiagram
    actor User
    participant UI as UI views
    participant CM as CorrectionManager
    participant M as Measurement (cardiac)
    participant F as TemplateFitter (geometry)
    participant A as AuditLog
    User->>UI: drag control point
    UI->>CM: apply_edit(view, frame, control_pts)
    CM->>CM: pin ED and ES
    opt edited frame is ED or ES
        CM->>M: recompute(view)
        M-->>CM: EDV, ESV, LVEF
    end
    CM->>F: refit(phase)
    F-->>CM: mesh
    CM->>A: append(entry)
    CM-->>UI: results_changed
    UI-->>User: updated LVEF and 3D view
```

Target: the whole exchange completes within 200 ms on the reference machine (proposed).

## 4. Data model

Defined in `cardiosight/models.py`. Filled diamonds are composition.

```mermaid
classDiagram
    Study *-- "1..2" Loop
    Study *-- "0..1" BiplaneResult
    Study *-- "0..1" SurfaceMesh
    Study *-- "*" AuditEntry
    Loop *-- "0..1" Calibration
    Loop *-- "*" FrameTrace
    Loop *-- "0..1" PhaseSelection
    Loop *-- "0..1" ViewMeasurement
    class Study { study_id; loops; result; mesh; audit }
    class Loop { view; frames; fps; calib; traces; phases; measurement }
    class FrameTrace { frame; points_mm; control_pts; origin; flag }
    class PhaseSelection { ed; es; origin; pinned }
    class ViewMeasurement { length_mm; diam_mm; volume_ml }
    class BiplaneResult { edv_ml; esv_ml; lvef_pct; method; warnings }
    class SurfaceMesh { vertices; faces; observed; phase_grid }
    class AuditEntry { time; view; frame; before; after; lvef_before; lvef_after }
    class Calibration { mm_per_px_x; mm_per_px_y; source }
```

## 5. Training and export

```mermaid
flowchart LR
    D["EchoNet-Dynamic + CAMUS"] --> T["Train 3 models x 2 regimes"] --> P["Pick best on CAMUS validation"]
    P --> E["Export ONNX, INT8 if accurate"] --> S["Ship in app build"] --> X["Final external test"]
    H["HMC-QU (held out)"] -.-> X
```

## 6. Use cases

Reader (trainee or clinician): load study, confirm views, calibrate video, run analysis, review
flagged frames, correct a boundary, override ED/ES, explore the 3D surface, export a report.
Researcher: run batch evaluation from the command line, benchmark models on the CPU, inspect
audit logs.
