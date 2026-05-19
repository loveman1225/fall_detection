# 实验日志

## 2026-05-15：真实 UniMiB pilot 实验

### 数据

- 数据目录：`C:/Users/16846/Desktop/fall-detection`
- ADL 文件：`adl_extractedUniMiB.mat`
- Fall 文件：`fall_extractedUniMiB.mat`
- 读取结果：`11771 x 151 x 3`
- 标签：17 类，ADL 映射为 `0-8`，fall 映射为 `9-16`
- 受试者：30 名，来自 labels 第 2 列

### 代码修正

- 扩展 UniMiB 加载器，使其支持包含 `adl_extractedUniMiB.mat` 和
  `fall_extractedUniMiB.mat` 的目录。
- 修正标签从 `1-17` 到 `0-16` 的映射，避免 PyTorch `CrossEntropyLoss`
  标签越界。
- 新增目录 pair loader 测试，验证类别映射和 subject 映射。

### 运行命令

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.train --config configs/unimib_tcn.yaml --data 'C:\Users\16846\Desktop\fall-detection' --epochs 3 --output-dir runs/unimib_real_pilot_3ep
python -m unimib_missing_fall.evaluate_missingness --checkpoint runs/unimib_real_pilot_3ep/best.pt --data 'C:\Users\16846\Desktop\fall-detection' --output-dir runs/unimib_real_pilot_3ep_eval
python -m unimib_missing_fall.plot_results runs/unimib_real_pilot_3ep_eval/missingness_metrics.csv --output runs/figures/unimib_real_pilot_3ep_missingness_curve.png
python -m unimib_missing_fall.baseline --config configs/unimib_tcn.yaml --data 'C:\Users\16846\Desktop\fall-detection' --classifier logreg --limit-runs 6 --output-dir runs/unimib_real_baseline_logreg_pilot
```

### 主模型 pilot 结果

3 epoch 训练后的测试集结果：

| 指标 | 数值 |
| --- | ---: |
| accuracy | 0.5871 |
| balanced accuracy | 0.4415 |
| macro-F1 | 0.4147 |
| weighted-F1 | 0.5643 |
| fall recall | 0.8002 |
| fall precision | 0.9899 |

这只是流程验证级 pilot，不是论文最终结果。训练轮数很短，模型尚未充分收敛。

### 缺失鲁棒性观察

基于 3 epoch checkpoint 的完整缺失评估已输出到：

- `runs/unimib_real_pilot_3ep_eval/missingness_metrics.csv`
- `runs/unimib_real_pilot_3ep_eval/missingness_metrics.json`
- `runs/figures/unimib_real_pilot_3ep_missingness_curve.png`

初步趋势：

- point missing 下性能随缺失率升高逐步下降，0.1 缺失率 macro-F1 约 0.473，
  0.6 缺失率 macro-F1 约 0.259。
- block missing 退化更明显，说明连续时间片段丢失比随机点缺失更难。
- channel missing 与 mixed missing 介于二者之间，但高缺失率下 fall recall
  仍有明显下降。

### 基线 pilot

已跑 `logreg + zero/mean/linear` 的前 6 个组合，输出到：

- `runs/unimib_real_baseline_logreg_pilot/baseline_metrics.csv`
- `runs/unimib_real_baseline_logreg_pilot/baseline_metrics.json`

线性插值在 point missing 0.1/0.2 下优于 zero/mean，但整体远低于 TCN pilot。
这说明深度时序模型方向是合理的，但后续仍需跑完整基线表。

### 下一步实验

- 跑 50 epoch 主模型，至少 3 个随机种子。
- 增加完整 baseline：zero、mean、linear 插补 + logreg/RF，必要时加入 KNN/SoftImpute。
- 加入消融：无 mask、无 reconstruction loss、不同缺失类型训练。
- 如果主模型结果稳定，再实现 Confidence-Bridge v2。

## 2026-05-15：真实 UniMiB 3-seed 主模型实验

### 运行内容

在真实 UniMiB 数据上运行 `MaskedTCNAutoencoderClassifier`，种子为
`35, 42, 118`。每个种子使用 `configs/unimib_tcn.yaml`，最多 50 epoch，
patience 为 10，实际会早停。

### 关键训练参数

| 参数 | 数值 |
| --- | --- |
| 输入形状 | `151 x 3` |
| 类别数 | `17` |
| 划分策略 | `subject_group` |
| test size | `0.2` |
| validation size | `0.15` |
| 训练缺失类型 | `mixed` |
| 训练缺失率 | `0.3` |
| block 缺失长度 | `8-35` |
| hidden channels | `64` |
| TCN levels | `4` |
| kernel size | `5` |
| dropout | `0.15` |
| 是否输入 mask | `true` |
| reconstruction weight | `0.2` |
| batch size | `128` |
| learning rate | `0.001` |
| weight decay | `0.0001` |
| max epochs | `50` |
| early stopping patience | `10` |
| 评估缺失率 | `0.1, 0.2, 0.3, 0.4, 0.5, 0.6` |
| 评估缺失类型 | `point, block, channel, mixed` |

实际训练轮数与最佳 epoch：

| seed | 实际 epoch 数 | best epoch | best val macro-F1 | best val accuracy |
| ---: | ---: | ---: | ---: | ---: |
| 35 | 30 | 20 | 0.5472 | 0.6884 |
| 42 | 28 | 18 | 0.6422 | 0.7377 |
| 118 | 45 | 35 | 0.6036 | 0.6995 |

输出目录：

- `runs/unimib_real_tcn_seed35`
- `runs/unimib_real_tcn_seed42`
- `runs/unimib_real_tcn_seed118`
- `runs/unimib_real_tcn_seed35_eval`
- `runs/unimib_real_tcn_seed42_eval`
- `runs/unimib_real_tcn_seed118_eval`
- `runs/unimib_real_tcn_3seed_summary`

### 完整测试集 3-seed 结果

| 指标 | mean | std |
| --- | ---: | ---: |
| accuracy | 0.7314 | 0.0217 |
| balanced accuracy | 0.6097 | 0.0229 |
| macro-F1 | 0.6090 | 0.0170 |
| weighted-F1 | 0.7311 | 0.0230 |
| fall recall | 0.9826 | 0.0032 |
| fall precision | 0.9698 | 0.0220 |

### 缺失鲁棒性 mean/std 表

聚合结果已保存到：

- `runs/unimib_real_tcn_3seed_summary/missingness_mean_std.csv`
- `runs/unimib_real_tcn_3seed_summary/missingness_mean_std.json`

几个可写进初步分析的结果：

- point missing：macro-F1 从 0.6419 ± 0.0086（10% 缺失）下降到
  0.5233 ± 0.0421（60% 缺失）。
- block missing：macro-F1 从 0.6137 ± 0.0064（10% 缺失）下降到
  0.3982 ± 0.0085（60% 缺失），说明连续片段缺失显著更难。
- channel missing：60% 缺失下 macro-F1 仍有 0.5590 ± 0.0303，当前模型对
  单轴/通道类缺失相对更稳。
- mixed missing：macro-F1 从 0.6209 ± 0.0120（10% 缺失）下降到
  0.5321 ± 0.0262（60% 缺失）。

### 当前判断

这一轮结果已经可以作为论文实验的第一版主结果雏形，但还不够投稿：

- 需要完整跑传统基线和消融实验，证明方法优势不是由划分或模型容量偶然造成。
- 需要检查 subject-independent 划分下每个类别的覆盖情况，避免某些类别在测试受试者中太少。
- 当前模型 fall recall 很高，但 macro-F1 仍有提升空间，下一步应优先实现
  Confidence-Bridge v2 或更强分类头。

## 2026-05-15：重构与 Confidence-Guided TCN smoke

### 已完成代码改动

- 新增统一模型工厂 `build_model(config)`，训练脚本和缺失评估脚本现在都通过
  `model.name` 构建模型。
- 新增 `ConfidenceGuidedTCNClassifier`：局部 mask 平均池化先验
  `prior_confidence`、可学习 `confidence_map`、硬融合补全信号 `x_completed`，
  以及 confidence 的 per-channel `mean/max/std` 分类摘要。
- 新增 `confidence_loss`，用于观测位置高 confidence、缺失位置贴近局部先验、
  并抑制缺失位置 confidence 全高。
- 新增 v2、v2 消融、v1 消融配置，并新增 `inspect_split` 与
  `inspect_confidence` 两个诊断入口。
- 新增完整长跑脚本：`scripts/run_full_refactor_plan.ps1`。

### 验证结果

- `python -m compileall src tests` 通过。
- 当前环境没有安装 `pytest`，因此用手动调用测试函数替代 pytest runner；
  模型、工厂、confidence loss 和 split 覆盖统计测试均通过。
- synthetic smoke 中，`masked_tcn` 工厂路径和 `confidence_tcn` 均完成 1 epoch
  训练，且 `confidence_tcn` checkpoint 能被缺失评估脚本正确加载。
- 真实 UniMiB split 覆盖检查完成，17 个类别在 train/val/test 中都非空。
- 真实 UniMiB `confidence_tcn` 1 epoch smoke 完成：

| 指标 | 数值 |
| --- | ---: |
| test accuracy | 0.4030 |
| test balanced accuracy | 0.2651 |
| test macro-F1 | 0.2130 |
| test weighted-F1 | 0.3261 |
| test fall recall | 0.6332 |
| test fall precision | 0.8416 |

该结果只用于验证代码链路，不作为论文对比。

### confidence 诊断

真实 1 epoch checkpoint 在 `mixed`/0.3 缺失配置下的 confidence 统计：

| 指标 | 数值 |
| --- | ---: |
| observed confidence mean | 0.6520 |
| missing confidence mean | 0.5999 |
| missing prior mean | 0.3273 |
| confidence min | 0.4762 |
| confidence max | 0.9543 |

初步看 confidence 已经能输出非退化范围，但缺失位置 confidence 仍偏高。正式
3-seed 前建议优先观察 seed 42 完整训练后的 confidence 分布，必要时降低
`target_missing_conf` 或提高 `confidence_missing_mean_weight`。

## 2026-05-15：完整重构计划实验结果

### 执行内容

已执行 `scripts/run_full_refactor_plan.ps1`，并补跑 v2 消融：

- split 覆盖检查；
- `logreg/RF` 完整 baseline；
- v1 no-mask 消融；
- v1 no-reconstruction 消融；
- v2 full 三 seed；
- v2 no-summary 三 seed；
- v2 no-confidence-loss 三 seed；
- 所有模型的缺失评估与 mean/std 聚合。

PowerShell 默认执行策略会阻止直接运行 `.ps1`，本次使用：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\run_full_refactor_plan.ps1
```

### 完整测试集 3-seed 结果

| 模型 | accuracy | balanced accuracy | macro-F1 | weighted-F1 | fall recall | fall precision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| v1 masked TCN | 0.7314 ± 0.0217 | 0.6097 ± 0.0229 | 0.6090 ± 0.0170 | 0.7311 ± 0.0230 | 0.9826 ± 0.0032 | 0.9698 ± 0.0220 |
| v1 no-mask | 0.7274 ± 0.0097 | 0.6022 ± 0.0139 | 0.5984 ± 0.0166 | 0.7267 ± 0.0066 | 0.9703 ± 0.0118 | 0.9734 ± 0.0091 |
| v1 no-reconstruction | 0.7465 ± 0.0133 | 0.6339 ± 0.0120 | 0.6291 ± 0.0129 | 0.7481 ± 0.0144 | 0.9792 ± 0.0107 | 0.9740 ± 0.0099 |
| v2 confidence full | 0.7262 ± 0.0244 | 0.6014 ± 0.0218 | 0.5954 ± 0.0145 | 0.7232 ± 0.0260 | 0.9782 ± 0.0081 | 0.9852 ± 0.0106 |
| v2 no-summary | 0.7223 ± 0.0203 | 0.6024 ± 0.0156 | 0.5988 ± 0.0104 | 0.7218 ± 0.0219 | 0.9843 ± 0.0099 | 0.9670 ± 0.0203 |
| v2 no-confidence-loss | 0.7349 ± 0.0270 | 0.6159 ± 0.0310 | 0.6095 ± 0.0317 | 0.7321 ± 0.0299 | 0.9814 ± 0.0119 | 0.9756 ± 0.0156 |

### 高缺失率关键结果

60% 缺失下的 macro-F1：

| 模型 | block 0.6 | mixed 0.6 |
| --- | ---: | ---: |
| v1 masked TCN | 0.3982 ± 0.0085 | 0.5321 ± 0.0262 |
| v1 no-reconstruction | 0.4402 ± 0.0431 | 0.5701 ± 0.0330 |
| v2 confidence full | 0.3978 ± 0.0178 | 0.5267 ± 0.0241 |
| v2 no-summary | 0.3770 ± 0.0076 | 0.5223 ± 0.0224 |
| v2 no-confidence-loss | 0.3955 ± 0.0157 | 0.5299 ± 0.0358 |

### baseline 结果

- `logreg` baseline 最好 macro-F1 约 0.1819，远低于 TCN 系列。
- `RF + linear` 在 point missing 下最好 macro-F1 约 0.5041，但仍低于主模型和
  no-reconstruction TCN。

### 当前结论

1. v2 confidence full 不应作为当前主模型。它在完整测试和高缺失下均未超过 v1。
2. v2 no-summary 与 full 差异很小，说明 confidence 摘要目前贡献不足。
3. v2 no-confidence-loss 明显好于 v2 full，说明当前 `confidence_loss` 设计可能拖累训练。
4. v1 no-reconstruction 是当前最强候选：完整测试 macro-F1 提升到
   0.6291 ± 0.0129，高缺失 `block/mixed 0.6` 也优于 v1。
5. 论文主线建议从“联合重建 + 分类”调整为“显式 mask 感知分类”，把
   reconstruction loss 作为负向消融结果来讨论。

### 下一步

- 优先把 `configs/unimib_tcn_no_reconstruction.yaml` 提升为候选主配置，重命名或新增
  一个更清晰的 `masked_tcn_classifier` 配置。
- 补充 v1 no-reconstruction 的 confusion matrix 和 per-class F1，确认 macro-F1
  提升来自多数类别改善，而不是牺牲少数跌倒类。
- 暂停继续优化 v2 confidence loss；如果要保留 v2，只作为附录消融或未来工作。

## 2026-05-15：no-reconstruction 三种子细粒度分析

### 新增代码

- 新增 `src/unimib_missing_fall/aggregate_per_class.py`，用于聚合多个
  `per_class_metrics.csv` 文件，按 `class_id/class_name/group` 输出
  `precision`、`recall`、`f1` 和 `support` 的 mean/std。
- `aggregate_per_class` 支持 `--synthetic`，可在无真实数据时生成 smoke 聚合输出。
- 新增 `tests/test_aggregate_per_class.py`，覆盖 per-class mean/std 聚合逻辑。

### 新增真实分析结果

已补齐 no-reconstruction 主候选模型在 seed 35、42、118 下的 `mixed 0.3` 和
`mixed 0.6` per-class/confusion 结果：

- `runs/analysis_no_recon_seed35_mixed03`
- `runs/analysis_no_recon_seed42_mixed03`
- `runs/analysis_no_recon_seed118_mixed03`
- `runs/analysis_no_recon_seed35_mixed06`
- `runs/analysis_no_recon_seed42_mixed06`
- `runs/analysis_no_recon_seed118_mixed06`

三种子 per-class 聚合结果：

- `runs/analysis_no_recon_mixed03_3seed_summary/per_class_mean_std.csv`
- `runs/analysis_no_recon_mixed03_3seed_summary/per_class_mean_std.json`
- `runs/analysis_no_recon_mixed06_3seed_summary/per_class_mean_std.csv`
- `runs/analysis_no_recon_mixed06_3seed_summary/per_class_mean_std.json`

### 关键数值

no-reconstruction 主模型在真实测试集上的新增细粒度评估整体指标如下：

| seed | missing | accuracy | balanced accuracy | macro-F1 | weighted-F1 | fall recall | fall precision |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 35 | mixed 0.3 | 0.7590 | 0.6597 | 0.6534 | 0.7594 | 0.9880 | 0.9920 |
| 118 | mixed 0.3 | 0.7566 | 0.6429 | 0.6347 | 0.7584 | 0.9798 | 0.9641 |
| 35 | mixed 0.6 | 0.6999 | 0.5830 | 0.5866 | 0.6999 | 0.9695 | 0.9799 |
| 118 | mixed 0.6 | 0.7003 | 0.5722 | 0.5706 | 0.7012 | 0.9710 | 0.9071 |

三种子 per-class 聚合显示，`mixed 0.6` 下 ADL 大类中的 `walking`、`running`、
`going_up`、`jumping`、`going_down` 仍保持较高 F1；跌倒细类中
`falling_syncope` 和 `falling_left` 明显较弱，`falling_obstacle` 在高缺失下
也有较大 seed 间波动。论文中应把这些类别作为 trade-off 单独解释，不应写成
no-reconstruction 在所有细类上全面提升。

### 验证

- `python -m compileall src tests` 通过。
- `python -m unimib_missing_fall.aggregate_per_class --synthetic --output-dir runs/smoke_aggregate_per_class`
  通过，并生成 smoke 聚合 CSV/JSON。
- 当前环境没有安装 `pytest`，因此未声明 pytest 通过；已手动调用新增测试函数完成
  smoke 验证。

## 2026-05-19：calibrated 缺失协议真实重跑结果

### TCN 最小正式矩阵

已完成 no-reconstruction、v1 masked TCN、no-mask 三个 calibrated 配置的 seeds
`35/42/118` 真实训练、完整缺失评估和三种子聚合。旧 legacy `runs/` 结果未覆盖。

聚合结果位置：

- `runs/unimib_real_tcn_no_reconstruction_calibrated_3seed_summary/missingness_mean_std.csv`
- `runs/unimib_real_tcn_calibrated_3seed_summary/missingness_mean_std.csv`
- `runs/unimib_real_tcn_no_mask_calibrated_3seed_summary/missingness_mean_std.csv`

关键三种子结果：

| model | clean macro-F1 | mixed 0.6 macro-F1 | block 0.6 macro-F1 | point 0.6 macro-F1 |
| --- | ---: | ---: | ---: | ---: |
| no-reconstruction calibrated | 0.5970 ± 0.0217 | 0.4898 ± 0.0301 | 0.4198 ± 0.0295 | 0.4895 ± 0.0352 |
| v1 masked TCN calibrated | 0.5946 ± 0.0394 | 0.4720 ± 0.0322 | 0.4246 ± 0.0355 | 0.4641 ± 0.0481 |
| no-mask calibrated | 0.6014 ± 0.0065 | 0.4468 ± 0.0190 | 0.3853 ± 0.0252 | 0.3606 ± 0.0308 |

### calibrated baseline

已完成 calibrated baseline single split reference：

- `runs/unimib_real_baseline_logreg_calibrated_full/baseline_metrics.csv`
- `runs/unimib_real_baseline_rf_calibrated_full/baseline_metrics.csv`

关键结果：

| baseline | best macro-F1 | mixed 0.6 macro-F1 | block 0.6 macro-F1 | point 0.6 macro-F1 |
| --- | ---: | ---: | ---: | ---: |
| logreg calibrated | 0.1897 | 0.1633 | 0.1654 | 0.1897 |
| RF + linear calibrated | 0.5081 | 0.3888 | 0.3286 | 0.4928 |

### 当前判断

1. calibrated 协议下，no-reconstruction 在 `mixed 0.6` 上仍高于 v1 masked TCN 和 no-mask；
   no-mask 的 clean macro-F1 略高，但高缺失鲁棒性明显弱于 mask-aware TCN。
2. `RF + linear` 是 calibrated baseline 中较强组合，但 `mixed 0.6` 和 `block 0.6`
   仍低于 calibrated TCN 三种子结果；`logreg` 仍明显较弱。
3. baseline 是 single split reference，不能与 TCN 三种子结果写成严格同级统计比较。
4. 下一步应先决定 calibrated 结果如何进入论文证据链，再修改论文表格脚本和 BSPC 正式稿。

### 表格整合决策

已在 `src/unimib_missing_fall/paper_tables.py` 中新增 calibrated 专用表输出，并保留原 legacy 四张论文表不变。新增表格位于：

- `runs/paper_tables/calibrated_tcn_clean_test.csv`
- `runs/paper_tables/calibrated_high_missing_robustness.csv`
- `runs/paper_tables/calibrated_baseline_comparison.csv`
- `runs/paper_tables/latex/calibrated_tcn_clean_test.tex`
- `runs/paper_tables/latex/calibrated_high_missing_robustness.tex`
- `runs/paper_tables/latex/calibrated_baseline_comparison.tex`

当前决策：legacy 表保留为原始可复现实验结果；calibrated 表作为缺失协议审查后的敏感性分析或修订版主表候选。若后续采用 calibrated 表进入 BSPC 正式稿，需要同步更新 Results、Discussion、Limitations 和投稿源码包。

### 验证

- 三个 calibrated TCN summary 目录均包含 `missingness_mean_std.csv` 和
  `missingness_mean_std.json`。
- 两个 calibrated baseline 目录均包含 `baseline_metrics.csv` 和
  `baseline_metrics.json`。
- `paper_tables` 已生成 calibrated CSV、Markdown、LaTeX 表格和 source trace。
- `python -m compileall src tests` 通过。
## 2026-05-19：BSPC 稿件纳入 calibrated sensitivity analysis

### 完成内容

已把 calibrated 缺失协议下的三张结果表纳入 Elsevier BSPC 修订稿，作为缺失协议审查后的 sensitivity analysis。legacy 表仍保留为原始可复现实验结果，calibrated 表用于支撑更审慎的鲁棒性表述。

新增或更新的 BSPC 文件：

- `docs/paper_latex_elsevier_bspc/main.tex`
- `docs/paper_latex_elsevier_bspc/calibrated_tcn_clean_test.tex`
- `docs/paper_latex_elsevier_bspc/calibrated_high_missing_robustness.tex`
- `docs/paper_latex_elsevier_bspc/calibrated_baseline_comparison.tex`
- `docs/paper_latex_elsevier_bspc/README_SUBMISSION.md`

产物：

- `runs/paper_build_elsevier_bspc/main.pdf`
- `runs/paper_submission_elsevier_bspc_calibrated/bspc_submission_preview_calibrated.pdf`
- `runs/paper_submission_elsevier_bspc_calibrated/bspc_source_package_calibrated.zip`

### 当前判断

1. BSPC 修订稿不再把 no-reconstruction 写成 clean test 下无条件最优，而是强调其在 calibrated high-mixed missingness 下相对 no-mask 更稳。
2. legacy per-class trade-off 表仍可作为原始协议下的类别诊断；该阶段 calibrated per-class/confusion 尚无对应结果，不能写成 calibrated 协议下的类别级结论。该缺口已在后续 no-reconstruction calibrated per-class trade-off 分析中补齐。
3. 下一步应补齐 no-reconstruction calibrated 的 `mixed 0.3` 与 `mixed 0.6` 三种子 per-class/confusion 分析。

### 验证

- Codex 当前可用 Tectonic 成功编译 `docs/paper_latex_elsevier_bspc/main.tex`，输出 `runs/paper_build_elsevier_bspc/main.pdf`。
- `tar -tf runs\paper_submission_elsevier_bspc_calibrated\bspc_source_package_calibrated.zip` 已核验源码包内容。
- 编译仍有非致命 Fontconfig / hbox warning。

## 2026-05-19：no-reconstruction calibrated per-class trade-off 分析

### 完成内容

已对 no-reconstruction calibrated 三种子 checkpoint 补做 `mixed 0.3` 与 `mixed 0.6` 的 per-class F1 和 confusion matrix 分析，并完成三种子 per-class 聚合。

单 seed 输出目录：

- `runs/analysis_no_recon_calibrated_seed35_mixed03`
- `runs/analysis_no_recon_calibrated_seed42_mixed03`
- `runs/analysis_no_recon_calibrated_seed118_mixed03`
- `runs/analysis_no_recon_calibrated_seed35_mixed06`
- `runs/analysis_no_recon_calibrated_seed42_mixed06`
- `runs/analysis_no_recon_calibrated_seed118_mixed06`

聚合输出目录：

- `runs/analysis_no_recon_calibrated_mixed03_3seed_summary`
- `runs/analysis_no_recon_calibrated_mixed06_3seed_summary`

### 关键数值

| setting | seed | macro-F1 | fall recall | missing seed |
| --- | ---: | ---: | ---: | ---: |
| mixed 0.3 | 35 | 0.5767 | 0.9827 | 403035 |
| mixed 0.3 | 42 | 0.6114 | 0.9836 | 403042 |
| mixed 0.3 | 118 | 0.6267 | 0.9786 | 403118 |
| mixed 0.6 | 35 | 0.4616 | 0.9110 | 406035 |
| mixed 0.6 | 42 | 0.4863 | 0.9498 | 406042 |
| mixed 0.6 | 118 | 0.5215 | 0.9358 | 406118 |

calibrated `mixed 0.6` 的 per-class 聚合显示：

- `running` F1 为 `0.9224 ± 0.0282`，`walking` F1 为 `0.7911 ± 0.0804`，`jumping` F1 为 `0.8114 ± 0.0938`。
- `falling_syncope` F1 为 `0.2446 ± 0.0804`，`falling_left` F1 为 `0.2278 ± 0.0537`，仍是主要低点。
- `falling_obstacle` F1 为 `0.4892 ± 0.1450`，seed 间波动较大。

### 当前判断

calibrated per-class 诊断与 legacy 诊断方向一致：高缺失下 ADL 大动作类仍较稳，部分跌倒细类存在明显 trade-off。正式论文中不能只用整体 macro-F1 表述鲁棒性；若把 calibrated 作为主要敏感性分析，应新增或并列展示 calibrated class trade-off 表。

### 验证

- 六个 `analyze_checkpoint` 命令均正常结束，输出 `metrics.json`、`per_class_metrics.csv/json` 和 `confusion_matrix.csv/json`。
- 两个 `aggregate_per_class` 命令均正常结束，输出 `per_class_mean_std.csv/json`。
- `python -m compileall src tests` 通过。

## 2026-05-19：calibrated class trade-off 表接入 BSPC 稿件

### 完成内容

已将 T22 的 calibrated per-class 聚合结果接入 `paper_tables.py`，新增紧凑版 `calibrated_class_tradeoff` 表。该表仅包含 6 个代表类，用于辅助说明 calibrated 协议下的类别级 sensitivity，不替代完整测试表、高缺失鲁棒性表或 legacy class trade-off 表。

产物：

- `runs/paper_tables/calibrated_class_tradeoff.csv`
- `runs/paper_tables/calibrated_class_tradeoff.md`
- `runs/paper_tables/latex/calibrated_class_tradeoff.tex`
- `docs/paper_latex_elsevier_bspc/calibrated_class_tradeoff.tex`

### 写作处理

BSPC 正文只加入一小段 calibrated class-level check，并明确该表不替代主 aggregate tables。Limitations 也同步改为：calibrated class-level table 是 compact sensitivity check，而不是主要鲁棒性证据。

### 验证

- `paper_tables` 已重新生成 8 张表，包含 `calibrated_class_tradeoff`。
- 已直接调用 `tests/test_paper_tables.py` 相关测试函数验证通过。
- `python -m compileall src tests` 通过。
- Tectonic 成功编译 `docs/paper_latex_elsevier_bspc/main.tex` 到 `runs/paper_build_elsevier_bspc/main.pdf`。
- 已刷新 `runs/paper_submission_elsevier_bspc_calibrated/bspc_source_package_calibrated.zip`，并用 `tar -tf` 确认包含 `calibrated_class_tradeoff.tex`。
