# Confidence-guided Imputation Model Plan

## Current Status

This file preserves the v2 confidence design and risk controls; it is no longer
the current main route. Full 3-seed experiments are complete, and the
`ConfidenceGuidedTCNClassifier` full/no-summary/no-confidence-loss variants do
not outperform the no-reconstruction TCN. The paper should treat v2 as an
appendix ablation or future work unless a new dedicated optimization round is
started.

The sections below are the historical v2 design plan, useful for explaining the
completed ablations or for future improvements.

## Goal

Add an imputation-plus-confidence mechanism on top of the current
`MaskedTCNAutoencoderClassifier`. This does not need to copy the old
Confidence-Bridge draft exactly, but it should preserve the strongest idea:
the model should reconstruct missing signals and pass reconstruction reliability
to the classifier.

## Proposed Model Name

Use **Confidence-Guided Masked TCN** in the paper and
`ConfidenceGuidedTCNClassifier` in code.

## Architecture

Inputs remain:

- `x_missing`: the `151 x 3` accelerometer window with missing values set to 0;
- `mask`: binary observation mask, where 1 means observed and 0 means missing.

Add three modules:

1. **Local observation prior**
   - Average-pool `mask` along time to obtain `prior_confidence`.
   - Interpretation: a missing point with more observed neighbors should be
     easier to reconstruct reliably.
   - Default kernel size: `9`; later ablate `5/9/15`.

2. **Learnable confidence head**
   - Input: `[x_missing, mask, prior_confidence]`.
   - Output: `confidence_map` with shape `151 x 3` and values in `0-1`.
   - Interpret confidence as a task-coupled reconstruction-reliability proxy,
     not as an externally calibrated probability.

3. **Confidence-guided imputation head**
   - Predict `x_recon`.
   - Use hard fusion:
     `x_completed = mask * x_missing + (1 - mask) * x_recon`
   - The classifier uses `x_completed` plus compact confidence statistics.

## Classifier Input

Use:

- TCN features from `x_completed`;
- global statistics of `confidence_map`.

Default confidence summary:

- per-channel mean;
- per-channel max;
- per-channel std.

This gives `3 channels x 3 statistics = 9` confidence features. It is simpler
and likely more robust than passing the full confidence map to the classifier.

## Loss

Recommended objective:

```text
L = L_cls + lambda_rec * L_rec + lambda_conf * L_conf
```

Defaults:

| Parameter | Default | Meaning |
| --- | ---: | --- |
| `lambda_rec` | `0.2` | Same as v1 for fair comparison |
| `lambda_conf` | `0.01` | Weak confidence regularization |
| `confidence_prior_kernel` | `9` | Temporal pooling kernel for mask prior |

Keep `L_conf` lightweight in v1. Encourage confidence to be high on observed
positions, not trivially high on all missing positions, and not completely
detached from the local observation prior.

## Comparisons

Minimum ablations:

| Model | Purpose |
| --- | --- |
| v1: Masked TCN Autoencoder | Historical reconstruction-loss baseline |
| v2: Confidence-Guided TCN | Full method |
| v2-no-summary | Confidence-guided imputation without confidence summary in classifier |
| v2-no-confidence-loss | Remove confidence regularization |
| v2-map-to-classifier | Feed full confidence map to classifier |

## Success Criteria

Prioritize these criteria, with all comparisons using the same seeds, splits,
missingness types, and missingness rates:

- better 17-class macro-F1, preferably at least `+0.02` or above `1 std` of
  the corresponding v1 metric;
- stronger performance under high missingness, especially `block/mixed 0.4-0.6`;
- high fall recall maintained, without trading away fall detection safety;
- reasonable parameter and training-time increase;
- interpretable performance drops when the confidence summary or confidence loss
  is removed.

If v2 is not much better on complete data but is clearly stronger under high
missingness, it can still be a strong paper contribution.

## Refactoring Plan

The refactor should first make the v1 framework reliable for multi-model,
multi-ablation, multi-seed comparisons. v2 should then be added as a small,
testable extension rather than a large one-shot rewrite.

### Phase 0: Freeze the v1 Evidence Chain

Before writing v2 code:

1. Check per-class coverage in train/validation/test under the subject-independent
   split and log class counts.
2. Run full classical baselines: `zero/mean/linear` imputation with `logreg/RF`,
   using the same split, missingness kinds, and missingness rates as v1.
3. Run v1 ablations:
   - `use_mask=false`;
   - `reconstruction_weight=0`;
   - optionally train on `point/block/channel` missingness instead of `mixed`.
4. Aggregate results into a single mean/std table so v2 has a stable reference.

### Phase 1: Refactor Model Construction

`train.py` and `evaluate_missingness.py` currently instantiate
`MaskedTCNAutoencoderClassifier` directly. Add a shared factory first:

1. Add `build_model(config)`, dispatching on `config["model"]["name"]`.
2. Default `model.name` to `masked_tcn` for backward-compatible configs.
3. Use the same factory from training, missingness evaluation, and future
   aggregation scripts.
4. Keep saving the full `config` in checkpoints so evaluation restores the
   correct model type.
5. Add smoke coverage for the `masked_tcn` factory path.

Acceptance criteria:

- the existing `configs/unimib_tcn.yaml` still runs, either unchanged or with
  only a default `model.name`;
- smoke training, missingness evaluation, and model tests pass;
- old v1 checkpoint compatibility is either preserved or explicitly documented.

### Phase 2: Implement the Minimal Confidence-Guided TCN

Add `configs/unimib_confidence_tcn.yaml` and
`ConfidenceGuidedTCNClassifier`. The first version should only close the minimal
loop:

1. reuse the existing `TemporalBlock`;
2. build `confidence_map` from `[x_missing, mask, prior_confidence]`;
3. predict `x_recon` and hard-fuse
   `x_completed = mask * x_missing + (1 - mask) * x_recon`;
4. extract TCN features from `x_completed`;
5. concatenate per-channel confidence `mean/max/std` to the classifier feature;
6. return at least `logits`, `reconstruction`, `confidence_map`, and
   `prior_confidence`.

Do not add the full-confidence-map classifier branch in the first pass. Keep
v2-full and v2-no-summary controlled by simple config switches.

### Phase 3: Specify the Confidence Loss

Use an interpretable lightweight regularizer first:

```text
L_conf =
  observed_weight * mean(mask * (1 - confidence_map)^2)
  + missing_prior_weight * mean((1 - mask) * (confidence_map - prior_confidence)^2)
  + missing_mean_weight * relu(mean((1 - mask) * confidence_map) - target_missing_conf)
```

Suggested defaults:

| Parameter | Default | Meaning |
| --- | ---: | --- |
| `lambda_conf` | `0.01` | Total confidence-loss weight |
| `observed_weight` | `1.0` | Observed positions should have high confidence |
| `missing_prior_weight` | `1.0` | Missing positions should follow the local observation prior |
| `missing_mean_weight` | `0.1` | Prevent all missing positions from becoming high confidence |
| `target_missing_conf` | `0.8` | Soft upper target, not a calibrated probability |

If training is unstable, first reduce `lambda_conf` to `0.001` rather than
changing the architecture.

### Phase 4: Experiment Order

1. Seed 42 synthetic smoke: forward, loss, checkpoint save/load, evaluation.
2. Seed 42 real-data short run: `3-5` epochs to inspect loss, confidence
   distribution, and metric sanity.
3. Seed 42 full real-data run against v1 seed 42.
4. If seed 42 shows no high-missingness gain, inspect confidence distributions
   and `L_conf` before running all seeds.
5. Main seeds: `35, 42, 118`.
6. v2 ablations:
   - v2-full;
   - v2-no-summary;
   - v2-no-confidence-loss;
   - v2-map-to-classifier as an optional higher-cost ablation.
7. Compare v1, v1 ablations, classical baselines, v2, and v2 ablations before
   deciding the paper's main model.

### Phase 5: Risk Controls

- If complete-data macro-F1 does not improve but `block/mixed 0.4-0.6` improves
  clearly, frame the contribution as missingness robustness rather than general
  classification improvement.
- If removing the confidence summary does not hurt, the summary is not yet a
  useful contribution.
- If confidence maps are unrelated to missing regions, describe confidence only
  as an internal auxiliary feature, not as a reliability explanation.
- If classical baselines approach or exceed v1/v2, add capacity checks,
  missingness-training ablations, or external-dataset validation.
