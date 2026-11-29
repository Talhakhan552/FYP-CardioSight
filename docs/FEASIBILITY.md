# Feasibility review (28 November 2026)

Web research done after a month with no merged work. Figures marked "estimate" were not
measured; everything else has a source. Re-check before quoting any number in the thesis.

## Verdict

The project is technically feasible. The risks are schedule, GPU access and two licences, not
the method.

| Target | Verdict | Why |
| --- | --- | --- |
| GT-mask LVEF within 2 points of CAMUS (O-04) | Likely | The official CAMUS EF notebook shows exactly how the reference was computed (O-03) |
| End-to-end LVEF within inter-observer variability | Likely | Inter-observer EF MAE is 8.5 to 13.4 points; the paper's U-Net reached 5.3 |
| Full analysis within 30 s | Likely | UNeXt runs 25 ms per 256 x 256 frame on a server CPU; about 200 frames is 2 to 10 s (estimate) |
| Recompute within 200 ms | Likely | An edit reruns Simpson and the closed-form radius-field fit only, not the network |
| INT8 changes LVEF by at most 1 point | Plausible for U-Net and UNeXt; risky for SegFormer-B0 | No published LVEF figure exists; the project must measure it |

## Findings that changed the plan

1. **CAMUS has no published 10 folds.** The site offers one official split, `database_split`
   (400 / 50 / 50 patients, close to the paper's split with a few corrections). It is a separate
   download from the NIfTI zip. Recorded as D-13.
2. **The CAMUS reference EF rule is known.** The official code
   (`vital/metrics/evaluate/clinical/heart_us.py`, `compute_left_ventricle_volumes`) resamples
   masks to isotropic spacing, takes the base as the longest near-straight contour stretch and the
   apex as the farthest point. Each view always gets 20 diameters, sampled at equal fractions of
   its own long axis. Only the disc height is shared: the longest of the four (A4C/A2C x ED/ES)
   lengths / 20. Volume = sum(a_i x b_i) x height x pi / 4, rounded to whole mL. The `EF` in
   `Info_*.cfg` is a whole percent. Evidence for O-03; no exception to D-05 (20 discs) is needed.
3. **Mask labels:** 0 background, 1 LV cavity, 2 myocardium, 3 left atrium. Nominal spacing is
   0.3 x 0.15 mm (anisotropic); read it from each NIfTI header, do not hard-code it.
4. **Shape model (O-06).** Unberath et al. (ISBI 2015) is still downloadable (78 MB), has an
   LV blood-pool surface separate from the myocardium, 10 phases, about 16 modes for 90%
   variance, built from only 20 CT scans. No licence is stated. The app needs only its mean LV
   cavity surface: `geometry.fit_surface` uses the closed-form radius-field fit at each disc
   height (`.claude/rules/analysis-core.md`), not shape-model modes. The licence still matters
   because that mean surface ships inside the installer.
5. **GPU and EchoNet (O-11).** All six runs need roughly 15 to 30 T4 GPU hours (estimate),
   which fits Kaggle's free 30 h/week. But the EchoNet-Dynamic agreement forbids redistribution;
   uploading it to a cloud service may breach it. Use the university server, or ask Stanford
   AIMI in writing. Every member registers individually. CAMUS (CC BY-NC-SA) does not carry
   this restriction, so the CAMUS-only runs can go to Kaggle or Colab, or a compact U-Net can
   train on an Apple-silicon laptop (PyTorch MPS), if the server is late.
6. **HMC-QU (O-12).** Kaggle has only the 109 A4C wall masks (`.mat`, 224 x 224, CC BY-NC-SA
   3.0 IGO). The videos are a separate request. No pixel spacing and no EF labels, so it tests
   segmentation and ED/ES detection only, as the brief already says.
7. **Quantisation (O-08).** Use ONNX Runtime static QDQ, S8S8, per-channel, opset 17, after
   `quant_pre_process`. For SegFormer keep LayerNorm, Softmax and GELU in FP32; fall back to
   dynamic or FP32 if LVEF moves more than 1 point.
8. **Packaging.** Pin PySide6 and pyvistaqt together (pyvistaqt broke with PySide6 6.7).
   Use `PySide6-Essentials` to cut size; expect 300 to 600 MB one-folder (estimate). VTK needs
   `vtkmodules` hidden imports in the spec. ONNX Runtime 1.32 still ships Python 3.11 wheels.

## Benchmarks to compare against (Leclerc et al. 2019, CAMUS)

| | Inter-observer | Intra-observer | Paper's U-Net |
| --- | --- | --- | --- |
| LV Dice ED / ES | 0.886-0.921 / 0.823-0.888 | 0.945 / 0.930 | 0.939 / 0.916 |
| LV Hausdorff ED / ES (mm) | 6.0-8.8 | 4.6 / 4.5 | 5.3 / 5.5 |
| EF MAE (points) | 8.5-13.4 | bias -2.3 +/- 5.7 | 5.3 |
| EDV / ESV MAE (mL) | 18.7-39.0 / 17.7-35.9 | 6.2 / 4.5 | 9.8 / 6.8 |

A 2M-parameter U-Net matches nnU-Net on CAMUS (LV Dice 0.93) at about 16x fewer parameters.

## Sources

- CAMUS collection and split: https://humanheart-project.creatis.insa-lyon.fr/database/#collection/6373703d73e9f0047faa1bc8
- CAMUS challenge page (spacing): https://www.creatis.insa-lyon.fr/Challenge/camus/databases.html
- CAMUS reference volume code: https://github.com/vitalab/vital/blob/dev/vital/metrics/evaluate/clinical/heart_us.py
- Leclerc et al. 2019: https://arxiv.org/abs/1908.06948
- Lightweight U-Net on CAMUS: https://arxiv.org/abs/2509.03631
- UNeXt: https://arxiv.org/abs/2203.04967
- Unberath model: https://www5.cs.fau.de/conrad/data/heart-model/
- Bai et al. shape model: https://github.com/UK-Digital-Heart-Project/Statistical-Shape-Model
- Rodero et al. meshes (CC BY 4.0): https://zenodo.org/records/4593739
- HMC-QU: https://www.kaggle.com/datasets/aysendegerli/hmcqu-dataset
- EchoNet-Dynamic terms: https://echonet.github.io/dynamic/
- ONNX Runtime quantisation: https://onnxruntime.ai/docs/performance/model-optimizations/quantization.html
- pyvistaqt and PySide6 6.7: https://github.com/pyvista/pyvistaqt/issues/578
