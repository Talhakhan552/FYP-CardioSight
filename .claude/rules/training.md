---
paths:
  - "training/**"
---

# Training rules

- Training code runs on the university GPU server and is never imported by the application.
- Read datasets from `data/` paths given in a config file; never hard-code personal paths.
- CAMUS uses the official `database_split` (400 training, 50 validation, 50 test patients, D-13); never move a patient between subsets.
- HMC-QU is loaded only by the external-test script in Milestone 6. No training, validation,
  model selection or threshold tuning may touch it (CLAUDE.md rule 2).
- Fix random seeds and save the full config, git commit hash and metrics for every run under
  `runs/` (gitignored).
- Candidate models: compact U-Net, U-NeXt and SegFormer-B0, each trained on CAMUS alone and with
  EchoNet-Dynamic pre-training. MobileSAM is out of the core comparison (D-08).
- Export to ONNX with a fixed opset and a dynamic batch axis. Quantise with static INT8 using
  calibration frames from the CAMUS training split only. Report the FP32 to INT8 change in both
  Dice and LVEF.
- Weights go to `weights/` and the team drive, never to git.
