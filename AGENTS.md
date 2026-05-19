# AGENTS.md

本文件是后续维护本项目时的入口说明。开始任何新任务前，先读本文件，再按下面的阅读顺序进入具体文档和代码。

## 长期规则

1. 每次完成任务后，必须把新增事实、关键决策或新产物追加到本文件的“维护日志”中。
2. 维护日志只记录对后续工作有用的信息，不记录无意义的过程流水账。
3. 项目说明和实验记录以中文为主；英文文档只作为同步版本，不应先改英文再反推中文。
4. 修改代码、配置或文档后，必须说明改了哪些文件、为什么改、如何验证。
5. 不要删除 `runs/` 中已有实验结果，除非用户明确要求清理。已有结果是论文追溯依据。
6. 论文收尾阶段必须维护 `docs/long_term_plan.zh-CN.md`。每次完成论文相关任务后，根据当前事实更新任务状态、执行记录和必要的任务删改说明。

## 当前结论

1. 当前主候选模型是 `configs/unimib_tcn_no_reconstruction.yaml`，不是原始 v1，也不是 v2 confidence。
2. 当前论文主线应调整为：显式 mask-aware 时序分类提升缺失信号下的多分类跌倒识别鲁棒性；重建辅助目标不一定有益，可能与判别目标冲突。
3. `ConfidenceGuidedTCNClassifier` 已实现并完成消融，但当前结果不足以作为主模型。它应暂时作为附录消融或 future work。
4. 传统 baseline 已跑完：`logreg` 明显较弱，`RF + linear` 也未超过 TCN 系列。
5. no-reconstruction 整体更强，但部分类别存在 trade-off，尤其 `falling_obstacle`、`falling_syncope`、`falling_left` 需要单独解释。
6. 当前论文收尾总路线以 `docs/long_term_plan.zh-CN.md` 为准；该文件记录最终预期、任务看板、执行顺序和任务删改规则。

## 推荐阅读顺序

1. 先读 `README.zh-CN.md`，了解项目用途、安装方式、数据入口和基本命令。
2. 再读 `docs/model_decision.zh-CN.md`，这是当前模型选择和论文主线的最高优先级决策文档。
3. 再读 `docs/experiment_log.zh-CN.md`，查看已经跑过的实验、关键指标、当前结论。
4. 再读 `docs/long_term_plan.zh-CN.md`，查看论文收尾的最终预期、任务看板和当前执行顺序。
5. 再读 `docs/next_steps.zh-CN.md`，查看短期可执行命令；如果它和 `model_decision.zh-CN.md` 冲突，以 `model_decision.zh-CN.md` 为准。如果它和 `long_term_plan.zh-CN.md` 冲突，应优先保留长期目标，并更新过时的短期步骤。
6. 如需复现论文表格、图或 LaTeX 编译，再读 `docs/reproducibility.zh-CN.md`。
7. 如需理解 v2 confidence 设计，再读 `docs/confidence_imputation_plan.zh-CN.md` 和 `docs/confbridge_reference.zh-CN.md`。
8. 如需写论文结构，再读 `docs/paper_outline.zh-CN.md` 和 `docs/model_selection.zh-CN.md`。
9. 英文文档 `*.en.md` 是中文文档的同步版本。中文更新后，如用户需要英文版，再同步英文。

## 长线规划使用规则

`docs/long_term_plan.zh-CN.md` 是从当前状态到英文 LaTeX 投稿稿的任务中枢。后续 AI 必须按下面方式使用：

1. 开始论文相关任务前，先定位 `long_term_plan.zh-CN.md` 中优先级最高且未完成的任务，除非用户明确指定其他任务。
2. 执行过程中如果发现任务已经过时、被覆盖或不再需要，不要无痕删除；应把状态改为 `merged`、`cancelled` 或 `deferred`，并写清原因。
3. 如果发现新任务，必须新增到任务看板，并说明新增依据、优先级、完成标准和依赖。
4. 每次完成任务后，必须在 `long_term_plan.zh-CN.md` 的“执行记录”追加：日期、完成内容、验证方式、剩余风险、下一步建议。
5. 如果本文件、`docs/next_steps.zh-CN.md` 和 `docs/long_term_plan.zh-CN.md` 对下一步的描述不一致，应同步更新，使长期目标、短期步骤和维护日志保持一致。
6. `AGENTS.md` 的维护日志记录关键事实和产物；`long_term_plan.zh-CN.md` 记录任务级进度和路线调整。两者都要更新，但不要重复写无意义流水账。

## 文档修改规则

1. `docs/model_decision.zh-CN.md` 只记录已经由实验支持的模型选择结论。不要把未经验证的猜想写成结论。
2. `docs/experiment_log.zh-CN.md` 只追加新实验，不改写旧实验结果。发现旧结论过时，应新增一节说明“更新后的判断”。
3. `docs/next_steps.zh-CN.md` 用于写可执行命令。每个命令必须包含配置、数据路径、输出目录。
4. `docs/confidence_imputation_plan.zh-CN.md` 只维护 v2 confidence 的设计和风险。当前 v2 不是主模型，这一点不能写反。
5. `README.zh-CN.md` 面向普通读者，只放稳定入口和简明命令，不放大量实验细节。
6. 如果修改中文文档并且对应英文版存在，除非用户只要求中文，否则应同步 `*.en.md`。
7. 不要在文档里写“可能已经”“应该跑过”这类模糊话。要写清楚“已完成”“未完成”“建议下一步”。
8. 长线任务不要直接删除历史；如需删改，按 `docs/long_term_plan.zh-CN.md` 的状态规则标记为 `merged`、`cancelled` 或 `deferred`。

## 代码阅读顺序

1. 数据加载：`src/unimib_missing_fall/data.py`
2. 缺失模拟：`src/unimib_missing_fall/missingness.py`
3. 数据划分：`src/unimib_missing_fall/splits.py`
4. 模型定义与工厂：`src/unimib_missing_fall/models.py`
5. 训练入口：`src/unimib_missing_fall/train.py`
6. 缺失评估：`src/unimib_missing_fall/evaluate_missingness.py`
7. baseline：`src/unimib_missing_fall/baseline.py`
8. 结果聚合：`src/unimib_missing_fall/aggregate_results.py`
9. 细粒度分析：`src/unimib_missing_fall/analyze_checkpoint.py`
10. split 和 confidence 诊断：`inspect_split.py`、`inspect_confidence.py`

## 代码修改规则

1. 新模型必须通过 `build_model(config)` 接入，不能只在 `train.py` 中硬编码实例化。
2. 新配置必须包含 `model.name`，并保留 `seed`、`split`、`missingness`、`train`、`evaluation` 五个配置块。
3. 训练和评估必须使用 checkpoint 内保存的完整 `config` 恢复模型，避免训练/评估模型不一致。
4. 新增脚本必须支持 `--synthetic`，方便无真实数据 smoke test。
5. 新增输出必须写入 `runs/<清晰实验名>/`，不要覆盖已有目录，除非是同一实验的明确重跑。
6. 指标字段应沿用现有名称：`accuracy`、`balanced_accuracy`、`macro_f1`、`weighted_f1`、`fall_recall`、`fall_precision`。
7. 不要把真实数据文件、checkpoint 或大型 `runs/` 结果移动到源码目录。
8. 若修改 `models.py` 的输出字典，必须确认 `train.py`、`evaluate_missingness.py`、`analyze_checkpoint.py` 仍能读取 `outputs["logits"]`。

## 配置文件说明

1. `configs/unimib_tcn.yaml`：原始 v1 masked TCN，保留作基准。
2. `configs/unimib_tcn_no_reconstruction.yaml`：当前主候选，去掉 reconstruction loss。
3. `configs/unimib_tcn_no_reconstruction_calibrated.yaml`：当前主候选的 calibrated 缺失协议版本，仅用于后续校准缺失协议重跑，不替代旧 legacy 结果。
4. `configs/unimib_tcn_calibrated.yaml`：原始 v1 masked TCN 的 calibrated 缺失协议版本，用于 calibrated 公平对照重跑。
5. `configs/unimib_tcn_no_mask_calibrated.yaml`：no-mask 消融的 calibrated 缺失协议版本，用于 calibrated 公平对照重跑。
6. `configs/unimib_tcn_no_mask.yaml`：mask 输入消融。
7. `configs/unimib_confidence_tcn.yaml`：v2 confidence full，不是当前主模型。
8. `configs/unimib_confidence_tcn_no_summary.yaml`：v2 去掉 confidence 摘要消融。
9. `configs/unimib_confidence_tcn_no_confidence_loss.yaml`：v2 去掉 confidence loss 消融。

修改配置时必须新建清晰命名的新文件，除非只是修正明显错误。不要悄悄改变已有实验配置，否则旧结果不可追溯。

## 实验结果位置

1. 原始 v1 三种子结果：`runs/unimib_real_tcn_seed35`、`seed42`、`seed118`
2. 当前主候选 no-reconstruction：`runs/unimib_real_tcn_no_reconstruction_seed35`、`seed42`、`seed118`
3. no-reconstruction 聚合：`runs/unimib_real_tcn_no_reconstruction_3seed_summary`
4. v2 full 聚合：`runs/unimib_real_confidence_tcn_3seed_summary`
5. v2 消融聚合：
   - `runs/unimib_real_confidence_tcn_no_summary_3seed_summary`
   - `runs/unimib_real_confidence_tcn_no_confidence_loss_3seed_summary`
6. baseline：
   - `runs/unimib_real_baseline_logreg_full`
   - `runs/unimib_real_baseline_rf_full`
7. 细粒度分析：
   - `runs/analysis_v1_seed42_mixed03`
   - `runs/analysis_v1_seed42_mixed06`
   - `runs/analysis_no_recon_seed42_mixed03`
   - `runs/analysis_no_recon_seed42_mixed06`
8. calibrated TCN 三种子结果：
   - no-reconstruction：`runs/unimib_real_tcn_no_reconstruction_calibrated_seed35`、`seed42`、`seed118`，聚合为 `runs/unimib_real_tcn_no_reconstruction_calibrated_3seed_summary`
   - v1 masked TCN：`runs/unimib_real_tcn_calibrated_seed35`、`seed42`、`seed118`，聚合为 `runs/unimib_real_tcn_calibrated_3seed_summary`
   - no-mask：`runs/unimib_real_tcn_no_mask_calibrated_seed35`、`seed42`、`seed118`，聚合为 `runs/unimib_real_tcn_no_mask_calibrated_3seed_summary`
9. calibrated baseline single split reference：
   - `runs/unimib_real_baseline_logreg_calibrated_full`
   - `runs/unimib_real_baseline_rf_calibrated_full`

## 运行与验证要求

1. 代码修改后至少运行：

```powershell
python -m compileall src tests
```

2. 当前环境没有安装 `pytest`。如果未安装 pytest，不要声称“pytest 通过”；应说明使用了手动测试或 smoke test。
3. 快速训练验证用 synthetic：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.train --config configs/unimib_tcn_no_reconstruction.yaml --synthetic --epochs 1 --output-dir runs/smoke_no_recon
```

4. 细粒度分析验证用：

```powershell
$env:PYTHONPATH='src'
python -m unimib_missing_fall.analyze_checkpoint --checkpoint runs/smoke_no_recon/best.pt --synthetic --output-dir runs/analysis_smoke_no_recon
```

5. 真实数据路径当前为：

```text
C:\Users\16846\Desktop\fall-detection
```

该目录内包含 `adl_extractedUniMiB.mat` 和 `fall_extractedUniMiB.mat`。

## 论文推进计划

当前优先目标不是继续发明新模型，而是把已有实验整理成可投稿的证据链。推荐按下面顺序推进。

### 阶段 1：补齐主模型细粒度证据

1. 对 no-reconstruction 的 seed 35、42、118 都生成 `mixed 0.3` 和 `mixed 0.6` 的 per-class F1 和 confusion matrix。
2. 新增 `aggregate_per_class` 脚本，把三种子的 per-class `precision`、`recall`、`f1` 聚成 mean/std。
3. 聚合后重点检查：整体 macro-F1 提升是否主要来自多数类别稳定改善，是否牺牲了关键跌倒细类。
4. 必须单独解释 `falling_obstacle`、`falling_syncope`、`falling_left` 的下降，不要写成“全面提升”。

### 阶段 2：整理论文主表

1. 完整测试表：v1 masked TCN、no-mask、no-reconstruction、v2 confidence、v2 消融和 baseline。
2. 高缺失鲁棒性表：优先展示 `block 0.6`、`mixed 0.6`，必要时补 `point/channel 0.6`。
3. baseline 对比表：突出 `logreg` 明显较弱，`RF + linear` 未超过 TCN 系列。
4. 关键类别 trade-off 表：同时展示 no-reconstruction 的主要提升类别和下降类别。

### 阶段 3：收束论文叙事

1. 方法命名建议使用 **Mask-aware TCN Classifier**，不要把主模型称为 autoencoder 主方法。
2. 论文贡献应写成：显式 mask-aware 时序分类提升缺失信号下的鲁棒性；reconstruction loss 在当前任务中可能与判别目标冲突。
3. v2 confidence 只作为附录消融或 future work，除非后续重新设计并跑出明确超过 no-reconstruction 的结果。
4. 先写中文论文主线草稿，再按需要同步英文摘要/标题/图表说明。

### 阶段 4：投稿前增强项

1. 如果目标期刊要求更强泛化证据，再考虑加入第二个公开 IMU 跌倒数据集。
2. 外部验证不是当前第一优先级；只有在 UniMiB 主证据链整理完后再决定是否增加。
3. 暂停优化 v2 confidence loss，除非用户明确要求把 v2 作为新的研究分支。

## 维护日志

### 2026-05-19

- 已完成 BSPC 稿件 calibrated 修订：`docs/paper_latex_elsevier_bspc/main.tex` 已纳入 calibrated sensitivity analysis，同时保留 legacy 表作为原始可复现实验结果。
- 已将三张 calibrated LaTeX 表片段复制到 BSPC 源码目录：`calibrated_tcn_clean_test.tex`、`calibrated_high_missing_robustness.tex`、`calibrated_baseline_comparison.tex`。
- BSPC calibrated 预览 PDF 位于 `runs/paper_submission_elsevier_bspc_calibrated/bspc_submission_preview_calibrated.pdf`，源码包位于 `runs/paper_submission_elsevier_bspc_calibrated/bspc_source_package_calibrated.zip`。
- 旧的 `runs/paper_submission_elsevier_bspc/` 包当前被系统占用或锁定，未强行覆盖；本次修订使用新的 calibrated 投稿包目录。
- 当前 BSPC 稿件仍需补齐作者、单位、通讯作者、基金、利益冲突、数据可用性和 CRediT 等投稿元信息；calibrated per-class/confusion 也尚未重跑，下一步任务为 no-reconstruction calibrated 的 `mixed 0.3/0.6` 三种子 per-class trade-off 分析。
- 已完成 no-reconstruction calibrated 在 `mixed 0.3` 和 `mixed 0.6` 下的 seeds `35/42/118` per-class/confusion 分析；聚合结果位于 `runs/analysis_no_recon_calibrated_mixed03_3seed_summary` 和 `runs/analysis_no_recon_calibrated_mixed06_3seed_summary`。
- calibrated `mixed 0.6` 聚合显示 `falling_syncope`、`falling_left` 仍是主要低点，`falling_obstacle` seed 间波动较大；下一步若继续补强论文，应决定是否新增 calibrated class trade-off 表并接入 `paper_tables.py` 与 BSPC 稿件。
- 已新增紧凑版 calibrated class trade-off 表：`runs/paper_tables/calibrated_class_tradeoff.*` 和 `docs/paper_latex_elsevier_bspc/calibrated_class_tradeoff.tex`；该表只作为 calibrated sensitivity check，不替代主鲁棒性表，也不替代 legacy class trade-off 表。
- BSPC calibrated 源码包已刷新，`runs/paper_submission_elsevier_bspc_calibrated/bspc_source_package_calibrated.zip` 现包含 `calibrated_class_tradeoff.tex`；预览 PDF 已重新编译并复制到 `runs/paper_submission_elsevier_bspc_calibrated/bspc_submission_preview_calibrated.pdf`。
- 已完成 BSPC calibrated 投稿产物同步与归档检查：最终取件路径为 `runs/paper_submission_elsevier_bspc_calibrated/bspc_submission_preview_calibrated.pdf` 和 `runs/paper_submission_elsevier_bspc_calibrated/bspc_source_package_calibrated.zip`。
- 归档检查目录为 `runs/submission_archive_check_2026-05-19/`，包含最终 PDF 副本、源码 zip 副本、`paper_tables_source_trace.json` 和 `archive_manifest.json`；`docs/submission_archive_check.zh-CN.md` 记录了同步范围、源码包内容、SHA256 校验和剩余人工项。

### 2026-05-15

- 已搭建 UniMiB-SHAR 缺失感知跌倒检测仓库，包括数据加载、缺失模拟、模型、训练、评估、baseline、绘图、测试和文档。
- 已支持真实 UniMiB 双文件目录格式，读取结果为 `11771 x 151 x 3`、17 类、30 名受试者。
- 已完成原始 v1 masked TCN 三种子主实验与缺失评估。
- 已实现 v2 confidence 模型、模型工厂、诊断脚本和完整消融。
- 已完成完整 baseline、v1 消融、v2 消融的三种子实验。
- 当前最强候选为 `configs/unimib_tcn_no_reconstruction.yaml`，完整测试 macro-F1 为 `0.6291 ± 0.0129`。
- 已新增 `analyze_checkpoint`，并完成 v1 seed42 与 no-reconstruction seed42 在 `mixed 0.3`、`mixed 0.6` 下的 per-class/confusion 分析。
- 已重构本文件，明确阅读顺序、修改规则、配置含义、实验结果位置和验证要求。
- 已完成一次项目路线审查：未发现需要推翻现有实验主线的代码级路线错误；主要问题是 README、model_selection、paper_outline、next_steps、confidence 规划和脚本默认值中残留旧路线表述，已统一调整为 no-reconstruction mask-aware TCN 为主线、v2 confidence 为附录消融或 future work。
- `scripts/train_unimib.ps1` 的默认配置已改为 `configs/unimib_tcn_no_reconstruction.yaml` 和当前本地数据目录；`scripts/run_full_refactor_plan.ps1` 已标注为历史复现实验脚本，避免误当作当前下一步路线。
- 已清理 `src/unimib_missing_fall/__pycache__` 和 `tests/__pycache__`，未删除任何 `runs/` 实验结果、真实数据或参考资料。
- 已将“下一步建议”升级为“论文推进计划”：先补 no-reconstruction 三种子 per-class 证据，再整理完整测试/高缺失/baseline/trade-off 四类论文表，随后写中文主线草稿；外部数据集验证暂列为投稿前增强项，不作为当前第一优先级。
- 已补齐 no-reconstruction seed35/42/118 在 `mixed 0.3`、`mixed 0.6` 下的 per-class/confusion 分析，并新增 `src/unimib_missing_fall/aggregate_per_class.py` 聚合脚本；三种子 per-class 聚合结果位于 `runs/analysis_no_recon_mixed03_3seed_summary` 和 `runs/analysis_no_recon_mixed06_3seed_summary`。
- per-class 聚合显示高缺失下 ADL 多数类仍较稳，但 `falling_syncope`、`falling_left` 明显较弱，`falling_obstacle` 波动较大；论文应作为 trade-off 单独解释。

### 2026-05-16

- 已新增 `src/unimib_missing_fall/paper_tables.py`，用于从现有 `runs/` 结果自动生成论文表格；支持 `--synthetic` smoke test，真实输出目录为 `runs/paper_tables/`。
- `runs/paper_tables/` 已生成四类论文表：完整测试主表、高缺失鲁棒性表、baseline 对比表、关键类别 trade-off 表，并同时输出 `.csv` 和 `.md`。
- 已新增 `docs/paper_draft.zh-CN.md`，固定当前中文论文主线：Mask-aware TCN Classifier 为主模型，reconstruction loss 作为负向消融讨论，v2 confidence 作为附录消融或 future work。
- 已新增 `tests/test_paper_tables.py` 覆盖 synthetic 表格生成与文件写出；已运行 `python -m compileall src tests`，并用 `$env:PYTHONPATH='src'; python -m unimib_missing_fall.paper_tables --synthetic --output-dir runs\smoke_paper_tables` 完成 smoke test。
- 已将 `docs/paper_draft.zh-CN.md` 从主线骨架扩写为论文正文草稿，纳入摘要草稿、四张自动生成论文表、完整测试/高缺失/baseline/per-class trade-off 分析和限制讨论。
- 已更新 `docs/next_steps.zh-CN.md`：论文主表和中文主线草稿标记为已完成；下一步调整为生成论文图和整理正式论文结构。
- 已新增 `src/unimib_missing_fall/paper_figures.py` 和 `tests/test_paper_figures.py`，支持从现有结果生成论文图；真实图输出位于 `runs/paper_figures/`，包含 macro-F1 缺失率曲线和关键类别 trade-off 柱状图的 `.png/.pdf`。
- `src/unimib_missing_fall/paper_tables.py` 已扩展为同时输出 LaTeX 表格片段到 `runs/paper_tables/latex/`，供英文稿直接 `\input`。
- 已新增英文 LaTeX 草稿 `docs/paper_latex/main.tex` 与参考文献占位文件 `docs/paper_latex/references.bib`；使用 Codex bundled Tectonic 编译通过，输出 `runs/paper_build/main.pdf`。
- 已新增 `docs/reproducibility.zh-CN.md`，记录论文表格、图、LaTeX 编译和常规验证命令；当前下一步是替换真实参考文献并按目标投稿模板调整。
- 已新增 `docs/long_term_plan.zh-CN.md` 作为论文收尾长线规划入口，明确最终预期、任务看板、状态定义、任务删改规则和执行记录要求；`AGENTS.md` 已补充如何使用该文件的规则。
- 已完成长线任务 T1：`docs/paper_latex/references.bib` 已替换为真实文献，`docs/paper_latex/main.tex` 正文引用已改用真实 citation key；为保证当前离线 Tectonic 编译稳定，`main.tex` 暂保留手写 `thebibliography`，同时同步维护真实 BibTeX 文件。
- T1 验证已完成：`rg -n "placeholder|Placeholder|Replace with" docs\paper_latex` 无匹配，Codex bundled Tectonic 已重新编译 `docs\paper_latex\main.tex` 并输出 `runs\paper_build\main.pdf`。
- 已完成长线任务 T2：`docs/paper_latex/main.tex` 的 Related Work 已扩写为 wearable fall recognition、missing time series and observation masks、reconstruction objectives and auxiliary-task conflict 三个小节；新增 BRITS 与 uncertainty weighting 参考文献，并同步 `references.bib` 与手写 `thebibliography`。
- T2 验证已完成：已检查 citation key 与参考文献条目对应关系，Codex bundled Tectonic 已重新编译 `docs\paper_latex\main.tex` 并输出 `runs\paper_build\main.pdf`；当前下一步为 T3 英文全文润色。
- 已完成长线任务 T3：`docs/paper_latex/main.tex` 已完成一轮英文全文润色，统一主模型、no-reconstruction、confidence-guided variant 等术语，并将 baseline 和整体提升表述改得更克制，避免把 macro-F1 提升写成所有类别或所有指标全面提升。
- T3 验证已完成：已用 `rg` 检查 placeholder 和过程语气残留，Codex bundled Tectonic 已重新编译 `docs\paper_latex\main.tex` 并输出 `runs\paper_build\main.pdf`；当前下一步为 T4 图表与论断一致性审查。
- 已完成长线任务 T4：已核对 `docs/paper_latex/main.tex` 的核心数字、caption、baseline 可比性说明和 trade-off 表述；`src/unimib_missing_fall/paper_tables.py` 的表格 caption 已同步调整，并已重新生成 `runs/paper_tables/`。
- T4 验证已完成：已运行 `$env:PYTHONPATH='src'; python -m unimib_missing_fall.paper_tables --output-dir runs\paper_tables`、`python -m compileall src tests` 和 Codex bundled Tectonic 编译；T5 因目标期刊/会议模板未确定仍 blocked，随后已执行 T6 最终复现与归档。
- 已完成长线任务 T6：当前通用 `article` 英文论文包已完成最终复现与归档；最终 PDF 为 `runs/paper_build/main.pdf`，表格位于 `runs/paper_tables/`，图位于 `runs/paper_figures/`。
- T6 验证已完成：已重新运行 `paper_tables`、`paper_figures`、`python -m compileall src tests` 和 Codex bundled Tectonic 编译；Tectonic 仍有非致命 Fontconfig / Underfull hbox warning。T5 因目标期刊/会议模板未确定仍 blocked，后续只有在用户提供目标模板或新投稿要求后再执行模板适配。
- 用户已指定 Elsevier `Biomedical Signal Processing and Control` 作为第一正式投稿版本，通用 `article` 版保留为母版。
- 已完成长线任务 T5：新增 `docs/paper_latex_elsevier_bspc/`，使用 Elsevier 官方 `elsarticle.cls`、`elsarticle-num.bst`、`elsarticle` frontmatter、keyword 和 BibTeX 流程；同目录包含表格片段与 PDF 图，避免 BSPC 投稿源码依赖子目录路径。
- T5 验证已完成：Codex bundled Tectonic 已成功编译 `docs\paper_latex_elsevier_bspc\main.tex`，输出 `runs\paper_build_elsevier_bspc\main.pdf`；BSPC 版仍需补齐作者、单位、通讯作者、基金、利益冲突和数据可用性等投稿元信息。

### 2026-05-17

- 用户确认投稿元信息先留空；已完成 BSPC 投稿源码包打包，源码包位于 `runs/paper_submission_elsevier_bspc/bspc_source_package.zip`，预览 PDF 位于 `runs/paper_submission_elsevier_bspc/bspc_submission_preview.pdf`。
- BSPC 源码包包含 `main.tex`、`references.bib`、`elsarticle.cls`、`elsarticle-num.bst`、4 个表格片段、2 个 PDF 图和 `README_SUBMISSION.md`；已用 `tar -tf` 检查包内容，并重新用 Codex bundled Tectonic 编译 BSPC 版 PDF 成功。
- 已完成 SCI/SCIE 投稿方向初筛：当前稿件更适合工程/生医信号/可穿戴传感器方向的中等难度 SCIE 期刊；优先候选为 `Biomedical Signal Processing and Control`、`IEEE Sensors Journal`、`Sensors`、`Medical & Biological Engineering & Computing`、`Medical Engineering & Physics`，`Scientific Reports` 或 `IEEE Access` 可作为保底/快速路径；正式投稿前需用 Clarivate Master Journal List 与学校认可目录核验当期收录、分区、APC 和模板。
- 已将项目初始化为 Git 仓库，并扩展 `.gitignore`：排除 `runs/`、顶层 UniMiB 真实数据与原始参考材料、checkpoint、Python 缓存、虚拟环境、本地 Codex/editor 状态和 LaTeX 辅助文件；源码、配置、测试、中文/英文文档和论文 LaTeX 源文件保留为可版本化内容。另新增 `.gitattributes` 固定主要文本源文件为 LF，并标记 PDF、图片、数据和模型文件为 binary。

### 2026-05-18

- 已完成一次缺失处理代码审查：未发现 mask 方向用反、训练/评估模型输入不一致或标准化数据泄漏；主要风险是 `src/unimib_missing_fall/missingness.py` 中 `channel` 与 `mixed` 的标称 `rate` 不等于实际缺失比例，且 `evaluate_missingness.py` 与 `analyze_checkpoint.py` 的 per-class 分析使用不同 seed 基准，导致论文主表与 per-class 结果可能不是同一组随机缺失样本。
- 已新增 `src/unimib_missing_fall/audit_missingness.py` 和 `tests/test_audit_missingness.py`，用于审计各缺失协议的实际缺失率；正式审计结果位于 `runs/missingness_audit/`，smoke 输出位于 `runs/missingness_audit_smoke/`。
- 缺失协议审计确认：legacy `point` 实际缺失率与标称 `rate` 基本一致；`block` 略高但默认阈值 `0.03` 内；`channel` 在 `0.1`、`0.2`、`0.5`、`0.6` 超阈值，`mixed` 在 `0.1`、`0.2`、`0.6` 超阈值。下一步应新增 calibrated 缺失协议并保留 legacy 复现路径，暂不重跑真实三种子实验。
- 已完成 calibrated 缺失协议修复：`MissingnessConfig` 新增 `protocol` 字段，默认仍为 `legacy`；显式设置 `protocol: calibrated` 时，`channel` 使用按通道独立 dropout，`mixed` 使用 complement allocation 合成 point/block/channel 组件，使实际缺失率贴近标称 `rate`。
- 已新增 `configs/unimib_tcn_no_reconstruction_calibrated.yaml` 作为主模型 calibrated 复现实验入口；完整 calibrated 审计输出位于 `runs/missingness_audit_calibrated/`，所有 `kind/rate` 均未超过默认 `0.03` 偏差阈值；已完成 synthetic 1 epoch smoke 训练，输出位于 `runs/smoke_no_recon_calibrated/`。
- 已完成 seed 与评估一致性修复：新增 `src/unimib_missing_fall/missingness_seeds.py`，`evaluate_missingness.py`、`analyze_checkpoint.py` 和 `baseline.py` 统一使用可追溯的 `missing_seed`；`evaluate_missingness.py` 与 `analyze_checkpoint.py` 均支持 `--missing-seed-base`，并在输出中记录 `missing_seed_base`、`missing_seed` 和缺失协议。
- T13 验证显示：在 synthetic smoke checkpoint 上，`evaluate_missingness` 与 `analyze_checkpoint` 对 `mixed 0.6` 使用同一 `missing_seed=406042`，输出 macro-F1 完全一致；后续 per-class 分析应使用同一 base seed 以保证与主评估表可追溯对齐。
- 已完成数据与 split 审查：扩展 `src/unimib_missing_fall/inspect_split.py`，新增 split group distribution、subject overlap 和 train-only standardization 摘要输出；真实审查结果位于 `runs/split_audit_real/`。
- T14 真实数据审查显示：UniMiB 真实数据为 `11771` 条、30 名受试者，当前 subject split 为 train/val/test `7365/1994/2412` 条、`19/5/6` 名受试者；三组 subject 无交叉，17 类在三个 split 中均有样本，fall 比例约为 train `0.3503`、val `0.3791`、test `0.3549`；标准化使用 train 统计量，train 标准化后最大均值绝对值约 `8.45e-08`、最大 std 误差约 `1.01e-06`。
- 已完成指标、聚合与论文表来源审查：新增 `tests/test_metrics.py` 锁定 fall 类集合为 `9-16`，`fall_recall/fall_precision` 按二分类 fall group 计算；`aggregate_results.py` 改为按 `(kind, rate, protocol)` 聚合并输出 `source_count`，避免 legacy/calibrated 混合。
- `paper_tables.py` 已新增 `source_trace.json`，记录完整测试主表、高缺失鲁棒性表、baseline 对比表和 class trade-off 表读取的 `runs/` 源文件；已重新生成 `runs/paper_tables/`，其中 `source_trace.json` 可用于追溯每张论文表的数据来源。
- 已完成 calibrated 真实实验重跑决策：新增 `docs/calibrated_rerun_plan.zh-CN.md`，决定先跑 no-reconstruction calibrated seed42 pilot，再视结果执行 no-reconstruction、v1 masked TCN、no-mask 三个 TCN 配置的 seeds `35/42/118` 最小正式矩阵；baseline calibrated 只作为 single split reference。
- 已新增 `configs/unimib_tcn_calibrated.yaml` 与 `configs/unimib_tcn_no_mask_calibrated.yaml`，并完成 synthetic 1 epoch smoke 训练，输出分别位于 `runs/smoke_tcn_calibrated/` 和 `runs/smoke_tcn_no_mask_calibrated/`；真实 calibrated 大实验尚未启动。
- 已完成 calibrated pilot 真实重跑：`configs/unimib_tcn_no_reconstruction_calibrated.yaml` seed42 真实训练输出位于 `runs/unimib_real_tcn_no_reconstruction_calibrated_seed42/`，完整缺失评估输出位于 `runs/unimib_real_tcn_no_reconstruction_calibrated_seed42_eval/`。
- T17 pilot 结果：clean test macro-F1 `0.6100`、fall recall `0.9907`；`block 0.6` macro-F1 `0.4159`、fall recall `0.9077`；`mixed 0.6` macro-F1 `0.4863`、fall recall `0.9498`，对应 `protocol=calibrated` 与 `missing_seed=406042`。pilot 链路稳定，但不能据此替代三种子正式结果。
- 已完成 calibrated 最小正式 TCN 矩阵：no-reconstruction、v1 masked TCN、no-mask 三个 calibrated 配置均已完成 seeds `35/42/118` 的真实训练、完整缺失评估和三种子聚合；未覆盖任何 legacy `runs/` 结果。
- T18 calibrated 三种子关键结果：clean test macro-F1 分别为 no-reconstruction `0.5970 ± 0.0217`、v1 masked TCN `0.5946 ± 0.0394`、no-mask `0.6014 ± 0.0065`；`mixed 0.6` macro-F1 分别为 `0.4898 ± 0.0301`、`0.4720 ± 0.0322`、`0.4468 ± 0.0190`；`block 0.6` macro-F1 分别为 `0.4198 ± 0.0295`、`0.4246 ± 0.0355`、`0.3853 ± 0.0252`。
- calibrated TCN 聚合结果位于 `runs/unimib_real_tcn_no_reconstruction_calibrated_3seed_summary/`、`runs/unimib_real_tcn_calibrated_3seed_summary/` 和 `runs/unimib_real_tcn_no_mask_calibrated_3seed_summary/`。

### 2026-05-19

- 已准备将项目源码上传到 GitHub 远端 `https://github.com/loveman1225/fall_detection.git`；上传范围限定为源码、配置、测试、中文/英文文档和 BSPC LaTeX 源文件，`.gitignore` 继续排除真实 UniMiB 数据、`runs/` 实验输出、checkpoint、投稿压缩包、本地缓存和原始参考材料。

- 已完成 calibrated baseline single split reference：`logreg` 输出位于 `runs/unimib_real_baseline_logreg_calibrated_full/`，`RF + linear` 输出位于 `runs/unimib_real_baseline_rf_calibrated_full/`；两个目录均包含 `baseline_metrics.csv` 和 `baseline_metrics.json`。
- calibrated baseline 关键结果：`logreg` 最好 macro-F1 `0.1897`，`mixed 0.6 + linear` macro-F1 `0.1633`，仍明显较弱；`RF + linear` 最好 macro-F1 `0.5081`，`mixed 0.6 + linear` macro-F1 `0.3888`、`block 0.6 + linear` macro-F1 `0.3286`、`point 0.6 + linear` macro-F1 `0.4928`。baseline 仍只能作为 single split reference，不应写成与 TCN 三种子同级的严格比较。
- 下一步建议执行 calibrated 结果整合决策：先决定 calibrated 表是否进入论文主表、legacy 结果如何标注保留，再修改 `paper_tables.py` 和 BSPC 正式稿。
- 已完成 calibrated 结果整合决策：`paper_tables.py` 保留 legacy 四张表不变，并新增 `calibrated_tcn_clean_test`、`calibrated_high_missing_robustness`、`calibrated_baseline_comparison` 三张表及对应 LaTeX 片段；`runs/paper_tables/source_trace.json` 已记录 calibrated TCN 与 baseline 来源。
- T20 决策：legacy 表保留为原始可复现实验结果，calibrated 表作为缺失协议审查后的敏感性分析或修订版主表候选；BSPC 正式稿暂不自动覆盖。calibrated 叙事应收窄为“mask-aware 在高缺失尤其 mixed 缺失下更稳”，不能写成 clean test 或所有高缺失场景全面领先。
