# Model Selection Discussion

## Recommended Main Direction

The current main model is an **explicit mask-aware TCN classifier**, using:

```text
configs/unimib_tcn_no_reconstruction.yaml
```

This route is stronger than the earlier "joint reconstruction and
classification" story because the full 3-seed experiments show that:

1. explicit observation-mask input helps robustness under missing signals;
2. removing reconstruction loss improves complete-test macro-F1 and high
   missingness robustness overall;
3. the current confidence-guided v2 design does not outperform the
   no-reconstruction TCN and should not be the main model.

The paper story should therefore be:

```text
Explicit mask-aware temporal classification improves multi-class fall
recognition robustness under missing signals; reconstruction as an auxiliary
objective is not always beneficial and may conflict with discrimination.
```

## Compared Model Families

| Family | Strength | Risk | Role in this project |
| --- | --- | --- | --- |
| Mask-aware TCN | Fast, stable on 151-step signals, directly uses observation masks | Some per-class trade-offs | Current main model |
| Masked TCN with reconstruction loss | Fits the imputation narrative | Experimentally weaker than no-reconstruction | Negative ablation/baseline |
| No-mask TCN | Tests the value of mask input | Uses less missingness information | Ablation |
| Confidence-Guided TCN | Good reliability-bridge story | Current full/no-summary/no-confidence-loss variants do not beat the main candidate | Appendix ablation or future work |
| Classical baselines | Checks whether simple methods are enough | `logreg` is weak; `RF + linear` still trails TCN | Comparison baseline |
| Transformer/Mamba/diffusion imputation | Possible extensions | More tuning cost and may distract from the current evidence chain | Not the main route |

## Current Choice

Writing and follow-up experiments should focus on `MaskedTCNAutoencoderClassifier`
with `reconstruction_weight: 0.0`:

- input: incomplete accelerometer sequence plus binary observation mask;
- encoder: residual dilated TCN blocks;
- classifier: pooled temporal embedding with a linear classifier;
- loss: 17-class cross-entropy classification;
- comparisons: original reconstruction variant, no-mask ablation, confidence v2
  ablations, and classical baselines.

Note: the code class name still contains `AutoencoderClassifier`, but the main
configuration disables reconstruction loss. Do not state that reconstruction
auxiliary learning is the main positive conclusion.
