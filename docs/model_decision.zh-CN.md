# 模型选择决策记录

## 当前阶段

项目已经完成第一轮完整重构实验。当前不再优先推进
`ConfidenceGuidedTCNClassifier` 作为主模型，而是把
`MaskedTCNAutoencoderClassifier` 去掉 reconstruction loss 后的版本作为新的主候选。

推荐主候选配置：

```text
configs/unimib_tcn_no_reconstruction.yaml
```

## 为什么调整主线

完整 3-seed 结果显示，原始 v1、v2 confidence 和 no-reconstruction 的表现如下：

| 模型 | 完整测试 macro-F1 | fall recall |
| --- | ---: | ---: |
| v1 masked TCN | 0.6090 ± 0.0170 | 0.9826 ± 0.0032 |
| v1 no-reconstruction | 0.6291 ± 0.0129 | 0.9792 ± 0.0107 |
| v2 confidence full | 0.5954 ± 0.0145 | 0.9782 ± 0.0081 |
| v2 no-summary | 0.5988 ± 0.0104 | 0.9843 ± 0.0099 |
| v2 no-confidence-loss | 0.6095 ± 0.0317 | 0.9814 ± 0.0119 |

60% 高缺失下：

| 模型 | block 0.6 macro-F1 | mixed 0.6 macro-F1 |
| --- | ---: | ---: |
| v1 masked TCN | 0.3982 ± 0.0085 | 0.5321 ± 0.0262 |
| v1 no-reconstruction | 0.4402 ± 0.0431 | 0.5701 ± 0.0330 |
| v2 confidence full | 0.3978 ± 0.0178 | 0.5267 ± 0.0241 |

结论：

- 显式 mask 输入是有价值的；
- reconstruction loss 当前没有帮助，反而削弱分类；
- v2 confidence full 没有超过 v1；
- 当前 confidence summary 贡献不足；
- 当前 confidence loss 可能拖累训练。

因此论文主线建议从：

```text
联合重建 + 分类提升缺失鲁棒性
```

调整为：

```text
显式 mask-aware 时序分类提升缺失信号下的多分类跌倒识别鲁棒性；
重建辅助目标不一定有益，可能与判别目标冲突。
```

## Calibrated 缺失协议后的收窄判断

2026-05-18 至 2026-05-19 完成缺失协议审查后的 calibrated 真实重跑。该结果不覆盖上述 legacy 结果，而是作为审查后的敏感性分析。

calibrated 三种子 TCN 结果如下：

| 模型 | clean macro-F1 | mixed 0.6 macro-F1 | block 0.6 macro-F1 | point 0.6 macro-F1 |
| --- | ---: | ---: | ---: | ---: |
| no-reconstruction calibrated | 0.5970 ± 0.0217 | 0.4898 ± 0.0301 | 0.4198 ± 0.0295 | 0.4895 ± 0.0352 |
| v1 masked TCN calibrated | 0.5946 ± 0.0394 | 0.4720 ± 0.0322 | 0.4246 ± 0.0355 | 0.4641 ± 0.0481 |
| no-mask calibrated | 0.6014 ± 0.0065 | 0.4468 ± 0.0190 | 0.3853 ± 0.0252 | 0.3606 ± 0.0308 |

calibrated baseline single split reference 如下：

| baseline | best macro-F1 | mixed 0.6 macro-F1 | block 0.6 macro-F1 | point 0.6 macro-F1 |
| --- | ---: | ---: | ---: | ---: |
| logreg calibrated | 0.1897 | 0.1633 | 0.1654 | 0.1897 |
| RF + linear calibrated | 0.5081 | 0.3888 | 0.3286 | 0.4928 |

由 calibrated 结果得到的收窄判断：

1. no-mask calibrated 在 clean test 上略高于 no-reconstruction calibrated，因此不能把“mask-aware clean test 绝对最优”作为 calibrated 结论。
2. no-reconstruction calibrated 在 `mixed 0.6` 和 `point 0.6` 上高于 no-mask，并且 `mixed 0.6` 高于 v1 masked TCN，支持“显式 mask-aware 分类在高缺失，尤其混合缺失下更稳”的主张。
3. `block 0.6` 下 no-reconstruction calibrated 与 v1 masked TCN calibrated 非常接近，v1 masked TCN 略高；论文不应写成 no-reconstruction 在所有高缺失场景均领先。
4. calibrated baseline 仍支持 TCN 路线：`RF + linear` 是较强 baseline，但 `mixed 0.6` 和 `block 0.6` 低于 calibrated TCN；`logreg` 明显较弱。

写作建议：legacy 表可作为当前原始实验结果保留；calibrated 表应作为审查后敏感性分析或修订版主表候选。正式改 BSPC 稿前，应先统一决定 legacy 与 calibrated 的呈现方式。

## 细粒度分析

已新增脚本：

```powershell
python -m unimib_missing_fall.analyze_checkpoint
```

已生成以下分析结果：

```text
runs/analysis_v1_seed42_mixed03/
runs/analysis_no_recon_seed42_mixed03/
runs/analysis_v1_seed42_mixed06/
runs/analysis_no_recon_seed42_mixed06/
```

每个目录包含：

- `metrics.json`
- `per_class_metrics.csv`
- `per_class_metrics.json`
- `confusion_matrix.csv`
- `confusion_matrix.json`

## seed 42 per-class 观察

### mixed 0.3

no-reconstruction 相比 v1 的主要 F1 提升：

| 类别 | v1 F1 | no-recon F1 | ΔF1 |
| --- | ---: | ---: | ---: |
| sitting_down | 0.4051 | 0.7312 | +0.3261 |
| going_down | 0.7913 | 0.8934 | +0.1021 |
| lying_down | 0.6452 | 0.7324 | +0.0872 |
| falling_forward | 0.4774 | 0.5497 | +0.0723 |
| falling_right | 0.3980 | 0.4685 | +0.0705 |

主要下降：

| 类别 | v1 F1 | no-recon F1 | ΔF1 |
| --- | ---: | ---: | ---: |
| falling_obstacle | 0.6411 | 0.5405 | -0.1006 |
| falling_syncope | 0.3123 | 0.2381 | -0.0742 |
| standing_up | 0.5591 | 0.5217 | -0.0374 |
| falling_back | 0.6051 | 0.5794 | -0.0257 |
| falling_left | 0.4257 | 0.4131 | -0.0126 |

### mixed 0.6

no-reconstruction 相比 v1 的主要 F1 提升：

| 类别 | v1 F1 | no-recon F1 | ΔF1 |
| --- | ---: | ---: | ---: |
| sitting_down | 0.2500 | 0.5750 | +0.3250 |
| going_down | 0.7213 | 0.8272 | +0.1059 |
| falling_protection | 0.1020 | 0.1986 | +0.0965 |
| falling_right | 0.2870 | 0.3772 | +0.0902 |
| going_up | 0.7353 | 0.8167 | +0.0814 |

主要下降：

| 类别 | v1 F1 | no-recon F1 | ΔF1 |
| --- | ---: | ---: | ---: |
| falling_obstacle | 0.5685 | 0.4900 | -0.0785 |
| falling_back | 0.5424 | 0.4715 | -0.0709 |
| falling_left | 0.3358 | 0.2708 | -0.0649 |
| falling_syncope | 0.2538 | 0.2172 | -0.0366 |
| jumping | 0.8359 | 0.8143 | -0.0216 |

## 风险判断

no-reconstruction 的整体 macro-F1 更高，但它并非无条件更安全：

- fall recall 略低于 v1；
- falling_obstacle、falling_syncope、falling_left 等跌倒类有下降；
- mixed 0.6 下整体提升较明显，但部分跌倒细类仍需要重点解释。

因此论文中不能只说“全面提升”。更稳的表述是：

```text
去掉重建辅助目标后，模型在整体 macro-F1 和多数缺失鲁棒性指标上提升；
但部分跌倒细类存在 trade-off，说明分类目标与重建目标之间的关系并非单调。
```

## 下一步执行命令

优先补充 no-reconstruction 的 3-seed per-class 稳定性分析：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.analyze_checkpoint --checkpoint runs/unimib_real_tcn_no_reconstruction_seed35/best.pt --data C:\Users\16846\Desktop\fall-detection --output-dir runs/analysis_no_recon_seed35_mixed03
python -m unimib_missing_fall.analyze_checkpoint --checkpoint runs/unimib_real_tcn_no_reconstruction_seed42/best.pt --data C:\Users\16846\Desktop\fall-detection --output-dir runs/analysis_no_recon_seed42_mixed03
python -m unimib_missing_fall.analyze_checkpoint --checkpoint runs/unimib_real_tcn_no_reconstruction_seed118/best.pt --data C:\Users\16846\Desktop\fall-detection --output-dir runs/analysis_no_recon_seed118_mixed03
```

然后补充 `mixed 0.6`：

```powershell
python -m unimib_missing_fall.analyze_checkpoint --checkpoint runs/unimib_real_tcn_no_reconstruction_seed35/best.pt --data C:\Users\16846\Desktop\fall-detection --missing-kind mixed --missing-rate 0.6 --output-dir runs/analysis_no_recon_seed35_mixed06
python -m unimib_missing_fall.analyze_checkpoint --checkpoint runs/unimib_real_tcn_no_reconstruction_seed42/best.pt --data C:\Users\16846\Desktop\fall-detection --missing-kind mixed --missing-rate 0.6 --output-dir runs/analysis_no_recon_seed42_mixed06
python -m unimib_missing_fall.analyze_checkpoint --checkpoint runs/unimib_real_tcn_no_reconstruction_seed118/best.pt --data C:\Users\16846\Desktop\fall-detection --missing-kind mixed --missing-rate 0.6 --output-dir runs/analysis_no_recon_seed118_mixed06
```

完成后再把 per-class F1 聚合为 mean/std 表，作为论文补充表。
