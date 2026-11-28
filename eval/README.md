# Evaluation (owner: Talha Khan)

Command-line evaluation on the reference machine. Scripts import the analysis core from
`cardiosight/` (never `app/` or `ui/`) and read datasets from `data/` paths given as arguments.
Results go to `runs/` (gitignored). Read `docs/PROJECT_BRIEF.md` for the metrics and targets.

HMC-QU is never read here. Its one external test lives in `training/eval_external.py`
(CLAUDE.md rule 2).

## Planned layout

| Path | Purpose |
| --- | --- |
| `metrics.py` | Dice, mean distance, Hausdorff, MAE, bias, limits of agreement, ICC |
| `measurement_gt.py` | Measurement module on CAMUS ground-truth masks: LVEF vs the CAMUS reference |
| `camus_lvef.py` | End-to-end LVEF on the CAMUS test split, including category agreement |
| `phases.py` | ED/ES frame error on EchoNet-Dynamic |
| `benchmark.py` | Full analysis time, recompute after an edit, memory |
