# Paper Outline

## Working Title

Robust Multi-class Smartphone-Accelerometer Fall Detection via Explicit
Mask-aware Temporal Classification

## Main Claim

When accelerometer signals contain realistic point, temporal block, channel, or
mixed missingness, a TCN classifier with explicit observation-mask input improves
overall macro-F1 and high-missingness robustness. Reconstruction is not a stable
source of gain in the current experiments; the no-reconstruction main candidate
is stronger than the reconstruction-assisted variant.

## Experiments

- UniMiB-SHAR 17-class classification under complete and incomplete signals.
- Missing rates from 10% to 60%.
- Subject-independent evaluation with split coverage checks.
- Comparison with `logreg/RF + zero/mean/linear` baselines.
- Ablations of mask input and reconstruction loss.
- Treat Confidence-Guided TCN as an appendix ablation or future work, not as the
  main model.
- Add 3-seed per-class F1 for no-reconstruction under `mixed 0.3` and
  `mixed 0.6`.

## Risks To Phrase Carefully

- No-reconstruction is stronger overall, but `falling_obstacle`,
  `falling_syncope`, and `falling_left` decline in some analyses.
- Do not claim a universal improvement. State that overall metrics and most
  missingness-robustness results improve, with per-class trade-offs.
- Current confidence v2 results are not strong enough to support a main-model
  contribution.

## Target Venues

Potential targets include Sensors, Biomedical Signal Processing and Control,
IEEE Access, and Applied Sciences. Re-check current SCI/JCR status and article
processing charges before submission.
