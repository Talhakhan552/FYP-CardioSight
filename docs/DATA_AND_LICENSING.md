# Data and licensing

## Rules

- Datasets, DICOM or video files and model weights are never committed, pasted into issues or
  pull requests, or uploaded to public services. `.gitignore` and `.claude/settings.json` block
  the usual paths, but the responsibility is ours.
- Every team member registers for each dataset individually; EchoNet-Dynamic requires this.
- Never share identifiable patient data with Claude or any other cloud tool. If the project later
  uses locally acquired data, that needs ethics approval and anonymisation first.

## Terms that bind this project

| Dataset | Terms | What we do |
| --- | --- | --- |
| EchoNet-Dynamic | Personal, non-commercial research only; no derivative works of the dataset; no use for diagnosis or patient care | Register individually; do not redistribute EchoNet-derived weights without written permission from Stanford |
| CAMUS | CC BY-NC-SA 4.0, non-commercial scientific research; cite the dataset paper | Cite Leclerc et al. (2019) in every output; release CAMUS-only weights only under compatible terms |
| HMC-QU | Terms on its distribution page | Confirm in Milestone 1 (open decision O-07 covers our own licence) |

## Local layout

Keep each dataset exactly as downloaded, so loaders can rely on the original structure.

```
data/                     gitignored
  camus/                  CAMUS as downloaded
  echonet_dynamic/        Videos/, FileList.csv, VolumeTracings.csv
  hmc_qu/                 HMC-QU as downloaded (read only by training/eval_external.py)
weights/                  gitignored; exported .onnx files, also kept on the team drive
runs/                     gitignored; training logs, configs and metrics
```
