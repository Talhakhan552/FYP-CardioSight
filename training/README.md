# Training (owner: Arslan Kamran)

Runs on the university GPU server. The application never imports anything from this folder;
it only loads the exported `.onnx` file from `weights/`. Read `.claude/rules/training.md` and
`docs/DATA_AND_LICENSING.md` before writing code here.

## Planned layout

| Path | Purpose |
| --- | --- |
| `configs/` | One YAML file per run: model, data paths, seed, augmentation |
| `data_prep/camus.py` | Load CAMUS images and masks, apply the official split (D-13) |
| `data_prep/echonet.py` | Turn EchoNet-Dynamic tracings into masks for pre-training |
| `data_prep/hmcqu.py` | Inner-edge endocardium from wall masks, plus the quality rule (Milestone 6 only) |
| `models/` | Compact U-Net, U-NeXt, SegFormer-B0 |
| `train.py` | Training loop; writes config, git hash and metrics to `runs/` |
| `export_onnx.py` | Fixed opset, dynamic batch axis |
| `quantize.py` | Static INT8 with calibration frames from the CAMUS training split |
| `eval_external.py` | The only script allowed to read HMC-QU |

## Six training runs

Three models (compact U-Net, U-NeXt, SegFormer-B0), each trained on CAMUS alone and with
EchoNet-Dynamic pre-training followed by CAMUS fine-tuning. Select on the CAMUS validation split by
Dice and LVEF mean absolute error.
