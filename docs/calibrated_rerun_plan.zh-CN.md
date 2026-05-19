# Calibrated 缺失协议真实实验重跑计划

本文件用于决定并固定 calibrated 缺失协议下的真实 UniMiB 重跑范围。旧实验结果不覆盖，统一视为 legacy missingness protocol 结果；calibrated 结果写入新的 `runs/` 目录。

## 决策结论

建议重跑 calibrated 真实实验，但采用分阶段最小矩阵：

1. 先跑 pilot：只跑 no-reconstruction seed 42，确认真实训练、评估、聚合链路稳定。
2. pilot 稳定后跑最小正式矩阵：no-reconstruction、v1 masked TCN、no-mask 三个 TCN 配置，各跑 seeds `35/42/118`。
3. baseline 作为 single split reference 重跑 `logreg` 与 `RF + linear`，不写成 3-seed TCN 严格同类比较。
4. v2 confidence 暂不纳入 calibrated 最小矩阵；除非 calibrated 主线结果改变论文结论，或用户明确要保留 v2 附录的 calibrated 对照。

当前执行状态：

1. pilot 已完成：no-reconstruction calibrated seed42 训练与完整缺失评估已写入 `runs/unimib_real_tcn_no_reconstruction_calibrated_seed42/` 和对应 `_eval/`。
2. 最小正式 TCN 矩阵已完成：no-reconstruction、v1 masked TCN、no-mask 三个 calibrated 配置均已完成 seeds `35/42/118` 训练、评估和三种子聚合。
3. baseline calibrated single split reference 已完成，输出位于 `runs/unimib_real_baseline_logreg_calibrated_full/` 和 `runs/unimib_real_baseline_rf_calibrated_full/`。

## 配置入口

```text
configs/unimib_tcn_no_reconstruction_calibrated.yaml
configs/unimib_tcn_calibrated.yaml
configs/unimib_tcn_no_mask_calibrated.yaml
```

三个配置均显式设置：

```yaml
missingness:
  protocol: calibrated
```

## Pilot 命令

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.train --config configs\unimib_tcn_no_reconstruction_calibrated.yaml --data . --seed 42 --output-dir runs\unimib_real_tcn_no_reconstruction_calibrated_seed42
python -m unimib_missing_fall.evaluate_missingness --checkpoint runs\unimib_real_tcn_no_reconstruction_calibrated_seed42\best.pt --data . --output-dir runs\unimib_real_tcn_no_reconstruction_calibrated_seed42_eval
```

Pilot 通过标准：

1. `best.pt`、`history.csv`、`test_metrics.json` 均生成。
2. `missingness_metrics.csv` 包含 `protocol=calibrated`、`missing_seed_base`、`missing_seed`。
3. 无训练/评估崩溃；指标无需超过 legacy，只需确认链路可复现。

## 最小正式矩阵

### no-reconstruction 主模型

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.train --config configs\unimib_tcn_no_reconstruction_calibrated.yaml --data . --seed 35 --output-dir runs\unimib_real_tcn_no_reconstruction_calibrated_seed35
python -m unimib_missing_fall.train --config configs\unimib_tcn_no_reconstruction_calibrated.yaml --data . --seed 42 --output-dir runs\unimib_real_tcn_no_reconstruction_calibrated_seed42
python -m unimib_missing_fall.train --config configs\unimib_tcn_no_reconstruction_calibrated.yaml --data . --seed 118 --output-dir runs\unimib_real_tcn_no_reconstruction_calibrated_seed118
```

### v1 masked TCN 对照

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.train --config configs\unimib_tcn_calibrated.yaml --data . --seed 35 --output-dir runs\unimib_real_tcn_calibrated_seed35
python -m unimib_missing_fall.train --config configs\unimib_tcn_calibrated.yaml --data . --seed 42 --output-dir runs\unimib_real_tcn_calibrated_seed42
python -m unimib_missing_fall.train --config configs\unimib_tcn_calibrated.yaml --data . --seed 118 --output-dir runs\unimib_real_tcn_calibrated_seed118
```

### no-mask 消融

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.train --config configs\unimib_tcn_no_mask_calibrated.yaml --data . --seed 35 --output-dir runs\unimib_real_tcn_no_mask_calibrated_seed35
python -m unimib_missing_fall.train --config configs\unimib_tcn_no_mask_calibrated.yaml --data . --seed 42 --output-dir runs\unimib_real_tcn_no_mask_calibrated_seed42
python -m unimib_missing_fall.train --config configs\unimib_tcn_no_mask_calibrated.yaml --data . --seed 118 --output-dir runs\unimib_real_tcn_no_mask_calibrated_seed118
```

## 评估与聚合

每个 checkpoint 训练完成后运行：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.evaluate_missingness --checkpoint <checkpoint_dir>\best.pt --data . --output-dir <checkpoint_dir>_eval
```

聚合命令模板：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.aggregate_results <eval35>\missingness_metrics.csv <eval42>\missingness_metrics.csv <eval118>\missingness_metrics.csv --output-dir <summary_dir>
```

建议 summary 目录：

```text
runs/unimib_real_tcn_no_reconstruction_calibrated_3seed_summary
runs/unimib_real_tcn_calibrated_3seed_summary
runs/unimib_real_tcn_no_mask_calibrated_3seed_summary
```

已生成的 calibrated TCN 三种子摘要：

| model | clean macro-F1 | mixed 0.6 macro-F1 | block 0.6 macro-F1 | point 0.6 macro-F1 |
|---|---:|---:|---:|---:|
| no-reconstruction calibrated | 0.5970 ± 0.0217 | 0.4898 ± 0.0301 | 0.4198 ± 0.0295 | 0.4895 ± 0.0352 |
| v1 masked TCN calibrated | 0.5946 ± 0.0394 | 0.4720 ± 0.0322 | 0.4246 ± 0.0355 | 0.4641 ± 0.0481 |
| no-mask calibrated | 0.6014 ± 0.0065 | 0.4468 ± 0.0190 | 0.3853 ± 0.0252 | 0.3606 ± 0.0308 |

## Baseline 重跑

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.baseline --config configs\unimib_tcn_no_reconstruction_calibrated.yaml --data . --classifier logreg --output-dir runs\unimib_real_baseline_logreg_calibrated_full
python -m unimib_missing_fall.baseline --config configs\unimib_tcn_no_reconstruction_calibrated.yaml --data . --classifier rf --output-dir runs\unimib_real_baseline_rf_calibrated_full
```

baseline 仍作为 single split reference，不应写成与 TCN 三种子同级的严格统计比较。

已生成的 calibrated baseline 结果摘要：

| baseline | best macro-F1 | mixed 0.6 macro-F1 | block 0.6 macro-F1 | point 0.6 macro-F1 |
|---|---:|---:|---:|---:|
| logreg calibrated | 0.1897 | 0.1633 | 0.1654 | 0.1897 |
| RF + linear calibrated | 0.5081 | 0.3888 | 0.3286 | 0.4928 |

上述 baseline 是 single split reference。`RF + linear` 是 baseline 中较强组合，但 `mixed 0.6` 和 `block 0.6` 仍低于 calibrated TCN 三种子结果；`logreg` 仍明显较弱。

## 表格整合状态

已在 `src/unimib_missing_fall/paper_tables.py` 中新增 calibrated 专用表输出，不覆盖 legacy 四张论文表：

```text
runs/paper_tables/calibrated_tcn_clean_test.csv
runs/paper_tables/calibrated_high_missing_robustness.csv
runs/paper_tables/calibrated_baseline_comparison.csv
runs/paper_tables/latex/calibrated_tcn_clean_test.tex
runs/paper_tables/latex/calibrated_high_missing_robustness.tex
runs/paper_tables/latex/calibrated_baseline_comparison.tex
```

整合决策：

1. legacy 表保留为原始可复现实验结果。
2. calibrated 表作为缺失协议审查后的敏感性分析或修订版主表候选。
3. BSPC 正式稿暂不自动覆盖；只有在确认采用 calibrated 结果后，再更新 LaTeX 正文、表格 input 和源码包。

## 暂不执行

1. 不覆盖任何 legacy `runs/` 目录。
2. 不把 calibrated 结果直接替换进 BSPC 投稿稿，直到最小正式矩阵跑完并重新生成表格。
3. 不重跑 v2 confidence，除非用户明确要求或 calibrated 主线结果显示 v2 对论文结论有必要。
