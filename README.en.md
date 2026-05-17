# Missing-aware Fall Detection on UniMiB-SHAR

This repository implements a research-ready baseline for robust multi-class
fall detection under missing smartphone accelerometer data.

The main task is 17-class classification on UniMiB-SHAR: 9 activities of daily
living and 8 fall types. The current main candidate is a missing-aware masked
TCN classifier that explicitly receives the observation mask. The first full
experiment round shows that `configs/unimib_tcn_no_reconstruction.yaml`, which
removes the reconstruction auxiliary loss, is the strongest configuration so
far. The original reconstruction model and the confidence-guided model are kept
as ablations.

The project studies:

- activity/fall-type classification from incomplete signals;
- the effect of explicit mask input on missingness robustness;
- whether reconstruction loss conflicts with the discriminative objective;
- robustness to point, block, channel, and mixed missingness.

## Project Structure

```text
configs/                    Experiment configs
docs/                       Paper-facing notes and model selection discussion
scripts/                    Command wrappers
src/unimib_missing_fall/    Python package
tests/                      Lightweight unit and smoke tests
```

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

## Data

The raw UniMiB-SHAR data is not committed. The current local experiments use
the repository root as the data directory:

```text
C:\Users\16846\Desktop\fall-detection
```

It contains:

```text
adl_extractedUniMiB.mat
fall_extractedUniMiB.mat
```

On a new machine, download the MATLAB files from the official dataset page,
place the ADL/Fall pair in a clear directory, and pass that directory with
`--data <dir>`.

Expected loader inputs:

- `adl_data` and `fall_data` or equivalent data matrices;
- `adl_labels` and `fall_labels` or equivalent label vectors;
- optional subject identifiers, if available.

The loader is intentionally defensive because public mirrors use slightly
different `.mat` key names. Run:

```powershell
python -m unimib_missing_fall.inspect_mat C:\Users\16846\Desktop\fall-detection\adl_extractedUniMiB.mat
```

to print available keys and shapes before training.

## Quick Smoke Test Without Data

```powershell
python -m unimib_missing_fall.train --config configs/unimib_tcn_no_reconstruction.yaml --synthetic --epochs 1 --output-dir runs/smoke_no_recon
python -m unimib_missing_fall.evaluate_missingness --checkpoint runs/smoke_no_recon/best.pt --synthetic --output-dir runs/smoke_no_recon_eval
python -m unimib_missing_fall.baseline --config configs/unimib_tcn_no_reconstruction.yaml --synthetic --output-dir runs/baseline_smoke
```

## Train On UniMiB-SHAR

```powershell
python -m unimib_missing_fall.train --config configs/unimib_tcn_no_reconstruction.yaml --data C:\Users\16846\Desktop\fall-detection --output-dir runs/unimib_real_tcn_no_reconstruction_new
python -m unimib_missing_fall.evaluate_missingness --checkpoint runs/unimib_real_tcn_no_reconstruction_new/best.pt --data C:\Users\16846\Desktop\fall-detection --output-dir runs/unimib_real_tcn_no_reconstruction_new_eval
python -m unimib_missing_fall.baseline --config configs/unimib_tcn_no_reconstruction.yaml --data C:\Users\16846\Desktop\fall-detection --output-dir runs/unimib_real_baseline_new
```

## Research Defaults

- primary split: subject-independent split when subject IDs are available;
- fallback split: stratified sample split;
- missingness types: `point`, `block`, `channel`, `mixed`;
- missing rates: `0.1, 0.2, 0.3, 0.4, 0.5, 0.6`;
- primary metrics: macro-F1, balanced accuracy, weighted-F1, accuracy;
- safety metrics: fall recall and fall precision.

See [docs/model_selection.en.md](docs/model_selection.en.md) for the model
direction, [docs/paper_outline.en.md](docs/paper_outline.en.md) for the paper
plan, [docs/experiment_log.en.md](docs/experiment_log.en.md) for experiment
progress, [docs/confidence_imputation_plan.en.md](docs/confidence_imputation_plan.en.md)
for the confidence-guided imputation plan, and
[docs/confbridge_reference.en.md](docs/confbridge_reference.en.md)
for lessons extracted from the previous Confidence-Bridge draft.
