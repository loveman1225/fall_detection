# Experiment Log

## 2026-05-15: Real UniMiB Pilot Experiment

### Data

- Data directory: `C:/Users/16846/Desktop/fall-detection`
- ADL file: `adl_extractedUniMiB.mat`
- Fall file: `fall_extractedUniMiB.mat`
- Loaded shape: `11771 x 151 x 3`
- Labels: 17 classes, ADL mapped to `0-8`, fall mapped to `9-16`
- Subjects: 30 subjects from the second label column

### Code Fixes

- Extended the UniMiB loader to support a directory containing
  `adl_extractedUniMiB.mat` and `fall_extractedUniMiB.mat`.
- Fixed label mapping from `1-17` to `0-16` for PyTorch `CrossEntropyLoss`.
- Added a directory pair-loader test for class and subject mapping.

### Commands

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.train --config configs/unimib_tcn.yaml --data 'C:\Users\16846\Desktop\fall-detection' --epochs 3 --output-dir runs/unimib_real_pilot_3ep
python -m unimib_missing_fall.evaluate_missingness --checkpoint runs/unimib_real_pilot_3ep/best.pt --data 'C:\Users\16846\Desktop\fall-detection' --output-dir runs/unimib_real_pilot_3ep_eval
python -m unimib_missing_fall.plot_results runs/unimib_real_pilot_3ep_eval/missingness_metrics.csv --output runs/figures/unimib_real_pilot_3ep_missingness_curve.png
python -m unimib_missing_fall.baseline --config configs/unimib_tcn.yaml --data 'C:\Users\16846\Desktop\fall-detection' --classifier logreg --limit-runs 6 --output-dir runs/unimib_real_baseline_logreg_pilot
```

### Main Model Pilot Results

Test results after 3 epochs:

| Metric | Value |
| --- | ---: |
| accuracy | 0.5871 |
| balanced accuracy | 0.4415 |
| macro-F1 | 0.4147 |
| weighted-F1 | 0.5643 |
| fall recall | 0.8002 |
| fall precision | 0.9899 |

This is a pipeline-validation pilot, not a final paper result. The model was
trained for only 3 epochs and is not fully converged.

### Missingness Robustness

Full missingness evaluation for the 3-epoch checkpoint was saved to:

- `runs/unimib_real_pilot_3ep_eval/missingness_metrics.csv`
- `runs/unimib_real_pilot_3ep_eval/missingness_metrics.json`
- `runs/figures/unimib_real_pilot_3ep_missingness_curve.png`

Initial observations:

- Under point missingness, performance decreases with the missing rate:
  macro-F1 is about 0.473 at 0.1 and about 0.259 at 0.6.
- Block missingness degrades faster, suggesting contiguous temporal loss is
  harder than random point loss.
- Channel and mixed missingness are intermediate, but fall recall still drops
  under high missingness.

### Baseline Pilot

Ran the first six `logreg + zero/mean/linear` combinations. Outputs:

- `runs/unimib_real_baseline_logreg_pilot/baseline_metrics.csv`
- `runs/unimib_real_baseline_logreg_pilot/baseline_metrics.json`

Linear interpolation is better than zero/mean filling at point missing 0.1/0.2,
but all are far below the TCN pilot. This supports the deep temporal modeling
direction, while the full baseline table still needs to be completed.

### Next Experiments

- Run the main model for 50 epochs with at least 3 random seeds.
- Complete baselines: zero, mean, linear imputation plus logreg/RF, then KNN or
  SoftImpute if useful.
- Add ablations: no mask, no reconstruction loss, and different training
  missingness types.
- Implement Confidence-Bridge v2 if the stable baseline is competitive.

## 2026-05-15: Real UniMiB 3-seed Main-model Experiment

### Runs

Ran `MaskedTCNAutoencoderClassifier` on the real UniMiB data with seeds
`35, 42, 118`. Each run used `configs/unimib_tcn.yaml`, up to 50 epochs, and
patience 10.

### Key Training Parameters

| Parameter | Value |
| --- | --- |
| Input shape | `151 x 3` |
| Number of classes | `17` |
| Split strategy | `subject_group` |
| Test size | `0.2` |
| Validation size | `0.15` |
| Training missingness kind | `mixed` |
| Training missingness rate | `0.3` |
| Block missing length | `8-35` |
| Hidden channels | `64` |
| TCN levels | `4` |
| Kernel size | `5` |
| Dropout | `0.15` |
| Mask input | `true` |
| Reconstruction weight | `0.2` |
| Batch size | `128` |
| Learning rate | `0.001` |
| Weight decay | `0.0001` |
| Max epochs | `50` |
| Early stopping patience | `10` |
| Evaluation missing rates | `0.1, 0.2, 0.3, 0.4, 0.5, 0.6` |
| Evaluation missing kinds | `point, block, channel, mixed` |

Actual epochs and best validation epochs:

| seed | epochs run | best epoch | best val macro-F1 | best val accuracy |
| ---: | ---: | ---: | ---: | ---: |
| 35 | 30 | 20 | 0.5472 | 0.6884 |
| 42 | 28 | 18 | 0.6422 | 0.7377 |
| 118 | 45 | 35 | 0.6036 | 0.6995 |

Output directories:

- `runs/unimib_real_tcn_seed35`
- `runs/unimib_real_tcn_seed42`
- `runs/unimib_real_tcn_seed118`
- `runs/unimib_real_tcn_seed35_eval`
- `runs/unimib_real_tcn_seed42_eval`
- `runs/unimib_real_tcn_seed118_eval`
- `runs/unimib_real_tcn_3seed_summary`

### Complete-test 3-seed Results

| Metric | mean | std |
| --- | ---: | ---: |
| accuracy | 0.7314 | 0.0217 |
| balanced accuracy | 0.6097 | 0.0229 |
| macro-F1 | 0.6090 | 0.0170 |
| weighted-F1 | 0.7311 | 0.0230 |
| fall recall | 0.9826 | 0.0032 |
| fall precision | 0.9698 | 0.0220 |

### Missingness Mean/std Table

Aggregated results were saved to:

- `runs/unimib_real_tcn_3seed_summary/missingness_mean_std.csv`
- `runs/unimib_real_tcn_3seed_summary/missingness_mean_std.json`

Initial observations:

- Point missingness: macro-F1 drops from 0.6419 ± 0.0086 at 10% missingness to
  0.5233 ± 0.0421 at 60%.
- Block missingness: macro-F1 drops from 0.6137 ± 0.0064 at 10% missingness to
  0.3982 ± 0.0085 at 60%, confirming that contiguous temporal loss is harder.
- Channel missingness: macro-F1 remains 0.5590 ± 0.0303 at 60%, suggesting the
  current model is relatively more robust to channel-like loss.
- Mixed missingness: macro-F1 drops from 0.6209 ± 0.0120 at 10% missingness to
  0.5321 ± 0.0262 at 60%.

### Current Assessment

These results are a first main-result draft, but not enough for submission:

- Complete classical baselines and ablations are still needed.
- Subject-independent class coverage should be checked.
- Fall recall is high, but macro-F1 should be improved; Confidence-Bridge v2 or
  a stronger classifier head is the next promising step.

## 2026-05-15: Refactor and Confidence-Guided TCN Smoke

### Code Changes

- Added a shared `build_model(config)` factory. Training and missingness
  evaluation now instantiate models through `model.name`.
- Added `ConfidenceGuidedTCNClassifier` with local mask-prior pooling as
  `prior_confidence`, a learnable `confidence_map`, hard-fused `x_completed`,
  and per-channel confidence `mean/max/std` classification summaries.
- Added `confidence_loss` for high confidence on observed positions, alignment
  with the local prior on missing positions, and a soft penalty against
  uniformly high missing confidence.
- Added v2, v2-ablation, and v1-ablation configs, plus `inspect_split` and
  `inspect_confidence` diagnostics.
- Added `scripts/run_full_refactor_plan.ps1` for the full long-run experiment
  sequence.

### Validation

- `python -m compileall src tests` passed.
- `pytest` is not installed in the current environment, so the relevant test
  functions were called manually; model, factory, confidence loss, and split
  coverage tests passed.
- Synthetic smoke passed for both `masked_tcn` and `confidence_tcn`, and
  missingness evaluation loaded a `confidence_tcn` checkpoint successfully.
- Real UniMiB split inspection found non-empty train/validation/test coverage
  for all 17 classes.
- Real UniMiB `confidence_tcn` 1-epoch smoke completed:

| Metric | Value |
| --- | ---: |
| test accuracy | 0.4030 |
| test balanced accuracy | 0.2651 |
| test macro-F1 | 0.2130 |
| test weighted-F1 | 0.3261 |
| test fall recall | 0.6332 |
| test fall precision | 0.8416 |

This is only a code-path smoke result, not a paper comparison.

### Confidence Diagnostics

For the real 1-epoch checkpoint under `mixed`/0.3 missingness:

| Metric | Value |
| --- | ---: |
| observed confidence mean | 0.6520 |
| missing confidence mean | 0.5999 |
| missing prior mean | 0.3273 |
| confidence min | 0.4762 |
| confidence max | 0.9543 |

The confidence output is non-degenerate, but missing-position confidence is
still high. Before the full 3-seed experiment, inspect seed 42 full-training
confidence distributions and consider lowering `target_missing_conf` or
increasing `confidence_missing_mean_weight` if needed.

## 2026-05-15: Full Refactor-Plan Experiment Results

### Runs Completed

Completed the full refactor-plan run and additional v2 ablations:

- split coverage inspection;
- full `logreg/RF` baselines;
- v1 no-mask ablation;
- v1 no-reconstruction ablation;
- v2 full, 3 seeds;
- v2 no-summary, 3 seeds;
- v2 no-confidence-loss, 3 seeds;
- missingness evaluation and mean/std aggregation for all model variants.

Because the default PowerShell execution policy blocks `.ps1` files, the full
script was run with:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\run_full_refactor_plan.ps1
```

### Complete-Test 3-Seed Results

| Model | Accuracy | Balanced accuracy | Macro-F1 | Weighted-F1 | Fall recall | Fall precision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| v1 masked TCN | 0.7314 ± 0.0217 | 0.6097 ± 0.0229 | 0.6090 ± 0.0170 | 0.7311 ± 0.0230 | 0.9826 ± 0.0032 | 0.9698 ± 0.0220 |
| v1 no-mask | 0.7274 ± 0.0097 | 0.6022 ± 0.0139 | 0.5984 ± 0.0166 | 0.7267 ± 0.0066 | 0.9703 ± 0.0118 | 0.9734 ± 0.0091 |
| v1 no-reconstruction | 0.7465 ± 0.0133 | 0.6339 ± 0.0120 | 0.6291 ± 0.0129 | 0.7481 ± 0.0144 | 0.9792 ± 0.0107 | 0.9740 ± 0.0099 |
| v2 confidence full | 0.7262 ± 0.0244 | 0.6014 ± 0.0218 | 0.5954 ± 0.0145 | 0.7232 ± 0.0260 | 0.9782 ± 0.0081 | 0.9852 ± 0.0106 |
| v2 no-summary | 0.7223 ± 0.0203 | 0.6024 ± 0.0156 | 0.5988 ± 0.0104 | 0.7218 ± 0.0219 | 0.9843 ± 0.0099 | 0.9670 ± 0.0203 |
| v2 no-confidence-loss | 0.7349 ± 0.0270 | 0.6159 ± 0.0310 | 0.6095 ± 0.0317 | 0.7321 ± 0.0299 | 0.9814 ± 0.0119 | 0.9756 ± 0.0156 |

### High-Missingness Results

Macro-F1 at 60% missingness:

| Model | Block 0.6 | Mixed 0.6 |
| --- | ---: | ---: |
| v1 masked TCN | 0.3982 ± 0.0085 | 0.5321 ± 0.0262 |
| v1 no-reconstruction | 0.4402 ± 0.0431 | 0.5701 ± 0.0330 |
| v2 confidence full | 0.3978 ± 0.0178 | 0.5267 ± 0.0241 |
| v2 no-summary | 0.3770 ± 0.0076 | 0.5223 ± 0.0224 |
| v2 no-confidence-loss | 0.3955 ± 0.0157 | 0.5299 ± 0.0358 |

### Baselines

- The best `logreg` baseline macro-F1 is about 0.1819, far below TCN variants.
- The best `RF + linear` point-missing macro-F1 is about 0.5041, still below the
  main TCN variants and the no-reconstruction TCN.

### Current Conclusion

1. v2 confidence full should not be the current main model.
2. v2 no-summary is close to v2 full, so the confidence summary is not yet a
   convincing contribution.
3. v2 no-confidence-loss is clearly better than v2 full, suggesting the current
   `confidence_loss` hurts training.
4. v1 no-reconstruction is the strongest current candidate: complete-test
   macro-F1 improves to 0.6291 ± 0.0129, and high-missingness `block/mixed 0.6`
   also improves over v1.
5. The paper story should shift from "joint reconstruction and classification"
   toward "explicit mask-aware classification", with reconstruction loss reported
   as a negative ablation.

### Next Step

- Promote `configs/unimib_tcn_no_reconstruction.yaml` to a candidate main
  config, possibly under a clearer `masked_tcn_classifier` name.
- Add confusion matrix and per-class F1 for v1 no-reconstruction.
- Pause confidence-loss optimization for now; keep v2 as an ablation or future
  work unless a new confidence objective is designed.

## 2026-05-15: No-Reconstruction 3-Seed Per-Class Analysis

### Code Added

- Added `src/unimib_missing_fall/aggregate_per_class.py` to aggregate multiple
  `per_class_metrics.csv` files by `class_id/class_name/group`, reporting
  mean/std for `precision`, `recall`, `f1`, and `support`.
- `aggregate_per_class` supports `--synthetic` for smoke verification without
  real data.
- Added `tests/test_aggregate_per_class.py` for the per-class mean/std logic.

### New Real-Data Analysis Outputs

Completed no-reconstruction per-class/confusion analysis for seeds 35, 42, and
118 under `mixed 0.3` and `mixed 0.6`:

- `runs/analysis_no_recon_seed35_mixed03`
- `runs/analysis_no_recon_seed42_mixed03`
- `runs/analysis_no_recon_seed118_mixed03`
- `runs/analysis_no_recon_seed35_mixed06`
- `runs/analysis_no_recon_seed42_mixed06`
- `runs/analysis_no_recon_seed118_mixed06`

3-seed per-class aggregate outputs:

- `runs/analysis_no_recon_mixed03_3seed_summary/per_class_mean_std.csv`
- `runs/analysis_no_recon_mixed03_3seed_summary/per_class_mean_std.json`
- `runs/analysis_no_recon_mixed06_3seed_summary/per_class_mean_std.csv`
- `runs/analysis_no_recon_mixed06_3seed_summary/per_class_mean_std.json`

### Key Numbers

New real-test detailed metrics for the no-reconstruction candidate:

| Seed | Missingness | Accuracy | Balanced accuracy | Macro-F1 | Weighted-F1 | Fall recall | Fall precision |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 35 | mixed 0.3 | 0.7590 | 0.6597 | 0.6534 | 0.7594 | 0.9880 | 0.9920 |
| 118 | mixed 0.3 | 0.7566 | 0.6429 | 0.6347 | 0.7584 | 0.9798 | 0.9641 |
| 35 | mixed 0.6 | 0.6999 | 0.5830 | 0.5866 | 0.6999 | 0.9695 | 0.9799 |
| 118 | mixed 0.6 | 0.7003 | 0.5722 | 0.5706 | 0.7012 | 0.9710 | 0.9071 |

The 3-seed per-class aggregate shows that under `mixed 0.6`, ADL classes such
as `walking`, `running`, `going_up`, `jumping`, and `going_down` remain strong.
Fall subclasses `falling_syncope` and `falling_left` remain weak, while
`falling_obstacle` has notable seed-to-seed variation under high missingness.
The paper should discuss these as trade-offs rather than claiming uniform
per-class improvement.

### Verification

- `python -m compileall src tests` passed.
- `python -m unimib_missing_fall.aggregate_per_class --synthetic --output-dir runs/smoke_aggregate_per_class`
  passed and wrote smoke CSV/JSON outputs.
- `pytest` is not installed in the current environment, so pytest was not
  reported as passing; the new test function was invoked manually as a smoke
  check.
