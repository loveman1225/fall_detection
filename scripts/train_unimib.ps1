param(
  [string]$Config = "configs/unimib_tcn_no_reconstruction.yaml",
  [string]$Data = "C:\Users\16846\Desktop\fall-detection",
  [string]$OutputDir = "runs/unimib_real_tcn_no_reconstruction_manual"
)

$env:PYTHONPATH = "src"
python -m unimib_missing_fall.train --config $Config --data $Data --output-dir $OutputDir
