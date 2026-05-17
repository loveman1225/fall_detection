$ErrorActionPreference = "Stop"
$env:PYTHONPATH = "src"

# Historical reproduction script for the completed full ablation round.
# It is not the current next-step route, and its output directories already
# exist in this workspace. Change the output names before rerunning unless an
# intentional same-experiment rerun has been decided.

$DataPath = "C:\Users\16846\Desktop\fall-detection"
$Seeds = @(35, 42, 118)

python -m unimib_missing_fall.inspect_split --config configs/unimib_tcn.yaml --data $DataPath --output-dir runs/unimib_real_split_inspection

python -m unimib_missing_fall.baseline --config configs/unimib_tcn.yaml --data $DataPath --classifier logreg --output-dir runs/unimib_real_baseline_logreg_full
python -m unimib_missing_fall.baseline --config configs/unimib_tcn.yaml --data $DataPath --classifier rf --output-dir runs/unimib_real_baseline_rf_full

foreach ($Seed in $Seeds) {
  python -m unimib_missing_fall.train --config configs/unimib_tcn_no_mask.yaml --data $DataPath --seed $Seed --output-dir "runs/unimib_real_tcn_no_mask_seed$Seed"
  python -m unimib_missing_fall.evaluate_missingness --checkpoint "runs/unimib_real_tcn_no_mask_seed$Seed/best.pt" --data $DataPath --output-dir "runs/unimib_real_tcn_no_mask_seed${Seed}_eval"

  python -m unimib_missing_fall.train --config configs/unimib_tcn_no_reconstruction.yaml --data $DataPath --seed $Seed --output-dir "runs/unimib_real_tcn_no_reconstruction_seed$Seed"
  python -m unimib_missing_fall.evaluate_missingness --checkpoint "runs/unimib_real_tcn_no_reconstruction_seed$Seed/best.pt" --data $DataPath --output-dir "runs/unimib_real_tcn_no_reconstruction_seed${Seed}_eval"

  python -m unimib_missing_fall.train --config configs/unimib_confidence_tcn.yaml --data $DataPath --seed $Seed --output-dir "runs/unimib_real_confidence_tcn_seed$Seed"
  python -m unimib_missing_fall.inspect_confidence --checkpoint "runs/unimib_real_confidence_tcn_seed$Seed/best.pt" --data $DataPath --output-dir "runs/unimib_real_confidence_tcn_seed${Seed}_confidence"
  python -m unimib_missing_fall.evaluate_missingness --checkpoint "runs/unimib_real_confidence_tcn_seed$Seed/best.pt" --data $DataPath --output-dir "runs/unimib_real_confidence_tcn_seed${Seed}_eval"

  python -m unimib_missing_fall.train --config configs/unimib_confidence_tcn_no_summary.yaml --data $DataPath --seed $Seed --output-dir "runs/unimib_real_confidence_tcn_no_summary_seed$Seed"
  python -m unimib_missing_fall.evaluate_missingness --checkpoint "runs/unimib_real_confidence_tcn_no_summary_seed$Seed/best.pt" --data $DataPath --output-dir "runs/unimib_real_confidence_tcn_no_summary_seed${Seed}_eval"

  python -m unimib_missing_fall.train --config configs/unimib_confidence_tcn_no_confidence_loss.yaml --data $DataPath --seed $Seed --output-dir "runs/unimib_real_confidence_tcn_no_confidence_loss_seed$Seed"
  python -m unimib_missing_fall.evaluate_missingness --checkpoint "runs/unimib_real_confidence_tcn_no_confidence_loss_seed$Seed/best.pt" --data $DataPath --output-dir "runs/unimib_real_confidence_tcn_no_confidence_loss_seed${Seed}_eval"
}

python -m unimib_missing_fall.aggregate_results `
  runs/unimib_real_confidence_tcn_seed35_eval/missingness_metrics.csv `
  runs/unimib_real_confidence_tcn_seed42_eval/missingness_metrics.csv `
  runs/unimib_real_confidence_tcn_seed118_eval/missingness_metrics.csv `
  --output-dir runs/unimib_real_confidence_tcn_3seed_summary

python -m unimib_missing_fall.aggregate_results `
  runs/unimib_real_confidence_tcn_no_summary_seed35_eval/missingness_metrics.csv `
  runs/unimib_real_confidence_tcn_no_summary_seed42_eval/missingness_metrics.csv `
  runs/unimib_real_confidence_tcn_no_summary_seed118_eval/missingness_metrics.csv `
  --output-dir runs/unimib_real_confidence_tcn_no_summary_3seed_summary

python -m unimib_missing_fall.aggregate_results `
  runs/unimib_real_confidence_tcn_no_confidence_loss_seed35_eval/missingness_metrics.csv `
  runs/unimib_real_confidence_tcn_no_confidence_loss_seed42_eval/missingness_metrics.csv `
  runs/unimib_real_confidence_tcn_no_confidence_loss_seed118_eval/missingness_metrics.csv `
  --output-dir runs/unimib_real_confidence_tcn_no_confidence_loss_3seed_summary

python -m unimib_missing_fall.aggregate_results `
  runs/unimib_real_tcn_no_mask_seed35_eval/missingness_metrics.csv `
  runs/unimib_real_tcn_no_mask_seed42_eval/missingness_metrics.csv `
  runs/unimib_real_tcn_no_mask_seed118_eval/missingness_metrics.csv `
  --output-dir runs/unimib_real_tcn_no_mask_3seed_summary

python -m unimib_missing_fall.aggregate_results `
  runs/unimib_real_tcn_no_reconstruction_seed35_eval/missingness_metrics.csv `
  runs/unimib_real_tcn_no_reconstruction_seed42_eval/missingness_metrics.csv `
  runs/unimib_real_tcn_no_reconstruction_seed118_eval/missingness_metrics.csv `
  --output-dir runs/unimib_real_tcn_no_reconstruction_3seed_summary
