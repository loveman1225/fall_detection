# Notes From `confbridge_paper.docx`

## What Is Reusable

The previous draft frames a strong research story around **reliability transfer
from imputation to classification**. Its method, Confidence-Bridge, learns a
confidence map from the corrupted signal, observation mask, and local mask
statistics; uses that map for imputation; and passes only compact global
confidence statistics to the classifier.

Reusable elements:

- problem framing: missing values degrade both signal integrity and classifier
  trust in reconstructed regions;
- method story: not just "where is missing" or "how to fill", but "how reliable
  is the filled signal for classification";
- experiment structure: representative result, multi-rate multi-seed robustness,
  mechanism ablation, capacity control, structured missingness, subject split,
  confidence quality, parameter count, and SMOTE/no-SMOTE comparison;
- caution: learned confidence should be described as a task-coupled internal
  bridge variable, not as externally calibrated probability.

## Numbers Worth Remembering

The draft reports UniMiB-SHAR 17-class experiments with 30 subjects, 11771
samples, 9 ADL classes, and 8 fall classes. In its 50% random-missing
representative result, Confidence-Bridge reached 0.9660 corrupted-input
accuracy. In the 30/50/70% random-missing mean-std table, it was overall the
most robust or tied best, especially under high missingness.

These numbers are useful for shaping expectations, but they should not be
copied into the new paper unless reproduced by the current codebase.

## How To Use It In This Repository

Keep the current `MaskedTCNAutoencoderClassifier` as the stable baseline. If the
baseline is competitive, add a v2 model with:

- local mask prior computed by temporal average pooling;
- learnable confidence residual over that prior;
- hard fusion that preserves observed values and reconstructs only missing
  positions;
- confidence summary features such as per-channel mean, max, and standard
  deviation for classification.
