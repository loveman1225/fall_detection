# 长线规划：英文 LaTeX 投稿稿收尾

本文档用于管理从当前状态到“可投稿前评审的英文 LaTeX 论文包”的长线任务。后续 AI 每次开始论文收尾相关任务时，应先读 `AGENTS.md`，再读本文档，并在完成任务后更新本文档的状态、判断和进度记录。

## 最终预期

最终交付物是一套可投稿前评审的英文 LaTeX 论文包，而不是继续刷模型分数。

完成标准：

1. `docs/paper_latex/main.tex` 能用 Codex bundled Tectonic 编译为 `runs/paper_build/main.pdf`。
2. `docs/paper_latex/references.bib` 不再包含 placeholder，正文引用真实文献。
3. 论文包含 Abstract、Introduction、Related Work、Method、Experimental Setup、Results、Discussion、Conclusion。
4. 表格来自 `runs/paper_tables/`，图来自 `runs/paper_figures/`，数字可追溯。
5. 结论保持克制：强调整体 macro-F1 和高缺失鲁棒性提升，同时承认 `falling_obstacle`、`falling_syncope`、`falling_left` 等类别存在 trade-off。
6. 不新增未经实验支持的模型 claim；不把 v2 confidence 写成主模型。
7. `docs/reproducibility.zh-CN.md` 和 `AGENTS.md` 已同步记录最终复现方式和关键产物。

## 使用规则

### 每次任务开始前

1. 先读 `AGENTS.md`。
2. 再读本文档的“当前状态”“任务看板”“执行记录”。
3. 如果任务涉及论文结论，再读 `docs/model_decision.zh-CN.md` 和 `docs/paper_draft.zh-CN.md`。
4. 如果任务涉及表格、图或编译，再读 `docs/reproducibility.zh-CN.md`。

### 每次任务完成后

AI 必须更新本文档：

1. 在“任务看板”中更新对应任务状态。
2. 在“执行记录”中追加日期、完成内容、验证方式和剩余风险。
3. 如果当前事实改变，应判断是否需要修改、合并、取消或新增任务。
4. 修改任务时必须写明原因；不要无痕删除任务。

### 任务删改规则

允许删改任务，但必须可追溯：

- 如果任务已被其他任务覆盖，状态改为 `merged`，并说明合并到哪个任务。
- 如果任务不再需要，状态改为 `cancelled`，并说明取消原因。
- 如果任务暂时不做，状态改为 `deferred`，并说明触发条件。
- 如果新增任务，必须说明新增依据，例如新发现的编译问题、投稿模板要求或用户新目标。

不要把旧任务直接从文档中删除，除非用户明确要求清理历史。

## 状态定义

- `pending`：未开始，且仍然需要做。
- `in_progress`：正在做。任一时刻原则上只应有一个主任务处于此状态。
- `done`：已完成，并记录了验证方式。
- `blocked`：被外部信息阻塞，例如目标期刊模板未确定。
- `deferred`：暂缓，不影响当前主线完成。
- `merged`：已合并到其他任务。
- `cancelled`：不再执行，必须写明原因。

## 当前状态

截至 2026-05-16，已完成：

1. 主模型确定为 `configs/unimib_tcn_no_reconstruction.yaml`，论文命名为 **Mask-aware TCN Classifier**。
2. no-reconstruction 三种子 per-class 证据已完成。
3. 四张论文表已生成到 `runs/paper_tables/`。
4. 两张论文图已生成到 `runs/paper_figures/`。
5. 英文 LaTeX 草稿已生成：`docs/paper_latex/main.tex`。
6. Tectonic 已成功编译出 `runs/paper_build/main.pdf`。
7. 真实参考文献已替换，Related Work 已扩写，英文全文已完成一轮术语和语气润色，图表与正文论断一致性审查已完成，最终复现与归档已完成；用户已指定 Elsevier BSPC 作为第一正式投稿版本，BSPC `elsarticle` 版本已生成并编译通过。

## 任务看板

| ID | 状态 | 优先级 | 任务 | 完成标准 | 依赖 |
|---|---|---:|---|---|---|
| T1 | done | P0 | 替换真实参考文献 | `references.bib` 中无 placeholder；`main.tex` 正文引用真实文献；PDF 编译通过 | 无 |
| T2 | done | P0 | 扩写 Related Work | Related Work 覆盖 IMU 跌倒识别、缺失时序建模、mask-aware/missingness indicator、重建辅助学习；引用真实文献 | T1 |
| T3 | done | P0 | 英文全文润色 | Abstract 到 Conclusion 语气一致、术语统一、无过度 claim；核心数字与表格一致 | T2 |
| T4 | done | P0 | 图表与论断一致性审查 | 所有正文数字可追溯到 `runs/paper_tables/`；图表 caption 与正文一致；明确 trade-off | T3 |
| T5 | done | P1 | 投稿模板适配 | 目标期刊/会议确定后，切换模板并调整表格、图、参考文献格式 | 用户提供目标模板 |
| T6 | done | P1 | 最终复现与归档 | `docs/reproducibility.zh-CN.md`、`docs/next_steps.zh-CN.md`、`AGENTS.md` 与最终状态一致；PDF 重新编译通过 | T4，T5 如已确定模板 |
| T7 | deferred | P2 | 第二公开 IMU 数据集外部验证 | 仅当投稿目标要求更强泛化证据时启动 | 用户明确要求或投稿反馈 |
| T8 | deferred | P2 | 重新设计 v2 confidence | 仅当用户决定开启新研究分支时启动 | 用户明确要求 |
| T9 | merged | P0 | 确认 SCI/SCIE 首投与备选期刊 | 首投目标已由用户指定为 Elsevier BSPC；备选期刊筛选暂不作为当前任务，后续需要时另行恢复或新增任务 | 用户确认目标优先级 |
| T10 | done | P1 | 打包 Elsevier BSPC 投稿源码包 | 在元信息暂留占位的前提下，生成 BSPC 源码 zip 和预览 PDF；记录包内文件和剩余人工补齐项 | T5 |
| T11 | done | P0 | 缺失协议审计 | 生成缺失率审计脚本、测试和 `runs/missingness_audit/` 事实表；确认 legacy 协议中哪些 `kind/rate` 的实际缺失率偏离标称值 | 用户要求缺失处理审查 |
| T12 | done | P0 | calibrated 缺失协议修复 | 保留 legacy 可复现路径，新增 calibrated 协议和配置；让 `channel`、`mixed` 的实际缺失率接近标称 `rate`，并通过测试锁定 | T11 |
| T13 | done | P0 | seed 与评估一致性审查 | 统一 missingness 主评估与 per-class 分析的 seed 规则，允许显式指定 base seed，使论文主表与 trade-off 表可追溯到同一组随机缺失样本 | T12 |
| T14 | done | P0 | 数据与 split 审查 | 检查 subject split 无交叉，输出 train/val/test 的 subject、类别分布和 fall/ADL 分布；确认标准化只用训练集统计量并补必要测试 | T13 |
| T15 | done | P0 | 指标、聚合与论文表审查 | 核查 fall 类集合、三种子聚合键和论文表 trace/manifest，确保表格数字来源可追溯且未混淆 single split baseline 与 3-seed TCN | T14 |
| T16 | done | P0 | calibrated 真实实验重跑决策 | 基于 T11-T15 审查结果，决定是否重跑 calibrated 主模型、对照模型和 baseline；若重跑，应先制定最小可接受重跑矩阵和输出目录命名 | T15 |
| T17 | done | P0 | calibrated pilot 真实重跑 | 先跑 no-reconstruction calibrated seed42 真实训练与完整缺失评估，确认真实链路稳定后再启动最小正式矩阵 | T16 |
| T18 | done | P0 | calibrated 最小正式矩阵重跑 | 跑 no-reconstruction、v1 masked TCN、no-mask 三个 TCN calibrated 配置的 seeds `35/42/118`，并完成缺失评估与三种子聚合 | T17 |
| T19 | done | P1 | calibrated baseline single split reference | 用 calibrated 配置重跑 `logreg` 和 `RF + linear` baseline，作为 single split reference；不得写成和 TCN 三种子同级的严格统计比较 | T18 |
| T20 | done | P1 | calibrated 结果整合决策 | 汇总 calibrated TCN 与 calibrated baseline，决定论文主表是否新增 calibrated 版本、是否保留 legacy 作为原始结果，并更新表格脚本/论文叙事 | T19 |
| T21 | done | P1 | BSPC 稿件 calibrated 修订 | 在用户确认采用 calibrated 表进入正式稿后，更新 BSPC LaTeX 正文、表格 input、caption 和讨论，不直接覆盖 legacy 复现记录 | T20 |
| T22 | done | P1 | calibrated per-class trade-off 分析 | 已补 no-reconstruction calibrated 在 `mixed 0.3/0.6` 下的三种子 per-class/confusion 分析，避免 per-class 只停留在 legacy 诊断 | T21 |
| T23 | done | P1 | calibrated class trade-off 表接入论文 | 已新增紧凑 calibrated class trade-off 表并接入 `paper_tables.py` 与 BSPC 稿件；legacy trade-off 表保留为原始协议可追溯结果 | T22 |
| T24 | done | P0 | BSPC calibrated 投稿产物同步与归档检查 | 重新生成并同步表格/图/PDF/源码包，生成归档检查目录和 SHA256 manifest，确认最终取件路径 | T23 |

## 推荐执行顺序

1. 当前通用 `article` 母版、Elsevier BSPC 第一正式版本和 BSPC 投稿源码包均已完成验证。
2. calibrated 三个 TCN 配置的最小三种子矩阵、baseline single split reference、no-reconstruction calibrated per-class trade-off 分析、calibrated class trade-off 表接入和 BSPC calibrated 投稿产物同步归档均已完成。
3. 下一步若继续推进正式投稿，应优先补齐作者、单位、通讯作者、Funding、Conflict of Interest、Data Availability、CRediT 和 Editorial Manager 可能要求的 highlights/cover letter/declaration。
4. 后续若用户提供作者信息、投稿反馈、备选期刊要求或新的目标模板，再新增相应任务。

## 关键约束

1. 不继续优化 v2 confidence loss，除非用户明确要求。
2. 不重跑真实训练实验，除非属于已确认的 calibrated 审查重跑矩阵、发现结果不可追溯或用户明确要求。
3. 不覆盖旧 `runs/` 实验结果；新增输出使用清晰目录。
4. 不把 baseline 的单次评估写成和 TCN 三种子结果完全同类的严格比较。
5. 不写“全面提升”；必须保留类别 trade-off。
6. 英文稿可先使用通用 `article`，目标期刊/会议确定后再套模板。

## 执行记录

### 2026-05-16

- 建立本文档作为论文收尾长线规划入口。
- 当前剩余主线被整理为 T1-T6；第二数据集验证和 v2 confidence 重新设计被列为 deferred，避免干扰当前投稿稿收尾。
- 后续 AI 完成任一任务后，应回到本文档更新任务状态、执行记录和必要的任务删改说明。
- 完成 T1：已用真实文献替换 `docs/paper_latex/references.bib` 中的 placeholder，并在 `docs/paper_latex/main.tex` 正文中改用真实 citation key；参考文献覆盖 UniMiB-SHAR、wearable fall detection、缺失时序/missingness indicator、TCN sequence modeling 和多任务 conflict。
- 验证方式：`rg -n "placeholder|Placeholder|Replace with" docs\paper_latex` 无匹配；使用 Codex bundled Tectonic 重新编译 `docs\paper_latex\main.tex` 到 `runs\paper_build\main.pdf` 成功。
- 剩余风险：当前 `main.tex` 为保证离线 Tectonic 编译稳定，仍使用手写 `thebibliography`；`references.bib` 已同步保留真实 BibTeX，目标模板确定后可再切换为模板要求的 BibTeX/BibLaTeX 流程。下一步建议执行 T2：扩写 Related Work。
- 完成 T2：已扩写 `docs/paper_latex/main.tex` 的 Related Work，分为 wearable fall recognition、missing time series and observation masks、reconstruction objectives and auxiliary-task conflict 三个小节；新增 BRITS 与 uncertainty weighting 参考文献，并同步更新 `docs/paper_latex/references.bib` 和手写 `thebibliography`。
- 验证方式：检查 `\cite{...}` 与 `\bibitem{...}` 对应关系；使用 Codex bundled Tectonic 重新编译 `docs\paper_latex\main.tex` 到 `runs\paper_build\main.pdf` 成功。
- 剩余风险：Related Work 已覆盖 T2 要求，但英文全文仍需整体术语、语气和 claim 一致性润色。下一步建议执行 T3：英文全文润色。
- 完成 T3：已对 `docs/paper_latex/main.tex` 从 Abstract 到 Conclusion 做一轮英文全文润色，统一 Mask-aware TCN Classifier、no-reconstruction、confidence-guided variant 等术语；删除或替换 `draft`、`best current`、`current full version`、`final narrative` 等过程语气；baseline 对比改为更克制的 reference baseline 表述。
- 验证方式：用 `rg` 检查 placeholder 和过程语气残留；使用 Codex bundled Tectonic 重新编译 `docs\paper_latex\main.tex` 到 `runs\paper_build\main.pdf` 成功。
- 剩余风险：本轮只做全文润色，没有逐项追溯表格、图、caption 与正文所有论断；下一步建议执行 T4：图表与论断一致性审查。
- 完成 T4：已核对 `docs/paper_latex/main.tex` 中核心数字与 `runs/paper_tables/` 一致，确认 baseline 不是 clean-test 三种子严格同类比较，并强化图表 caption 与正文说明；`src/unimib_missing_fall/paper_tables.py` 的 LaTeX caption 文案已同步调整并重新生成 `runs/paper_tables/`。
- 验证方式：运行 `$env:PYTHONPATH='src'; python -m unimib_missing_fall.paper_tables --output-dir runs\paper_tables`、`python -m compileall src tests`、Codex bundled Tectonic 编译 `docs\paper_latex\main.tex` 到 `runs\paper_build\main.pdf`，并用 `rg` 检查核心数字、caption、baseline single-split 说明和 trade-off 关键词。
- 剩余风险：尚未按具体投稿模板调整版式；T5 仍因目标期刊/会议未确定而 blocked。随后已执行 T6：最终复现与归档。
- 完成 T6：已对当前通用 `article` 英文论文包执行最终复现与归档，重新生成 `runs/paper_tables/` 和 `runs/paper_figures/`，并重新编译 `runs/paper_build/main.pdf`。
- 验证方式：运行 `$env:PYTHONPATH='src'; python -m unimib_missing_fall.paper_tables --output-dir runs\paper_tables`、`$env:PYTHONPATH='src'; python -m unimib_missing_fall.paper_figures --output-dir runs\paper_figures`、`python -m compileall src tests`、Codex bundled Tectonic 编译 `docs\paper_latex\main.tex` 到 `runs\paper_build\main.pdf`；同时检查最终表格、图和 PDF 文件均存在。
- 剩余风险：Tectonic 编译仍有非致命 Fontconfig/Underfull hbox warning；T5 仍因目标期刊/会议未确定而 blocked。下一步只有在用户提供目标模板或新投稿要求后再执行模板适配。
- 完成 SCI/SCIE 投稿方向初筛：当前稿件更适合工程/生医信号/可穿戴传感器方向的中等难度 SCIE 期刊，而不是高门槛临床或顶级生医信息学期刊；建议候选包括 `Biomedical Signal Processing and Control`、`IEEE Sensors Journal`、`Sensors`、`Medical & Biological Engineering & Computing`、`Medical Engineering & Physics`，并把 `Scientific Reports` 或 `IEEE Access` 作为保底/快速路径。
- 验证方式：查阅期刊官网、出版商页面、IEEE title list/期刊页面以及 Web of Science/Clarivate 公开说明；剩余风险是期刊 SCI/SCIE/ESCI 状态、分区和 APC 会变化，正式投稿前必须用 Clarivate Master Journal List 和学校认可目录逐项核验。下一步建议执行 T9，确定首投与备投顺序后再执行 T5 模板适配。
- 完成 T5：用户指定“以 Elsevier BSPC 投稿格式作为第一正式版本；通用 article 版作为母版保留”。已保留 `docs/paper_latex/main.tex` 通用母版，并新增 `docs/paper_latex_elsevier_bspc/` 作为 Elsevier BSPC 投稿版；T9 合并到本次目标确认，不再作为当前待办。
- T5 产物：`docs/paper_latex_elsevier_bspc/main.tex` 使用 `elsarticle`、`\journal{Biomedical Signal Processing and Control}`、`\begin{frontmatter}`、`\begin{keyword}`、`elsarticle-num` 参考文献样式；同目录包含 `elsarticle.cls`、`elsarticle-num.bst`、`references.bib`、4 个表格片段和 2 个 PDF 图，避免投稿源码依赖子目录路径。
- 验证方式：已使用 Codex bundled Tectonic 编译 `docs\paper_latex_elsevier_bspc\main.tex` 到 `runs\paper_build_elsevier_bspc\main.pdf` 成功；已用 `rg` 确认 BSPC 版 `main.tex` 不再引用 `runs/` 或上级目录路径。
- 剩余风险：BSPC 版本作者姓名、单位、通讯作者信息仍为占位；Tectonic 编译有非致命 Fontconfig 与少量 hbox warning。后续需在正式提交前补齐作者信息，并按最终 Elsevier Editorial Manager 要求上传源文件。

### 2026-05-17

- 完成 T10：用户确认投稿元信息先留空；已新增 `docs/paper_latex_elsevier_bspc/README_SUBMISSION.md`，说明 BSPC 源码包内容和作者/单位/基金/利益冲突/数据可用性等占位项，并生成 `runs/paper_submission_elsevier_bspc/bspc_source_package.zip` 与 `runs/paper_submission_elsevier_bspc/bspc_submission_preview.pdf`。
- 验证方式：使用 `tar -tf runs\paper_submission_elsevier_bspc\bspc_source_package.zip` 检查源码包包含 `main.tex`、`references.bib`、`elsarticle.cls`、`elsarticle-num.bst`、4 个表格片段、2 个 PDF 图和 `README_SUBMISSION.md`；重新用 Codex bundled Tectonic 编译 BSPC 版 PDF 成功。
- 剩余风险：源码包仍故意保留作者元信息占位；正式投稿前必须补齐作者、单位、通讯作者、Funding、Conflict of Interest、Data Availability、CRediT 等信息，并按 Editorial Manager 当次要求检查是否需要 highlights、cover letter、graphical abstract 或 declaration 文件。

### 2026-05-18

- 完成 T11：已新增 `src/unimib_missing_fall/audit_missingness.py` 和 `tests/test_audit_missingness.py`，生成 legacy 缺失协议实际缺失率审计表；正式输出位于 `runs/missingness_audit/`，包含 `missingness_audit.csv`、`missingness_audit_by_seed.csv` 和 `manifest.json`。
- 审计结论：`point` 与标称 `rate` 基本一致；`block` 实际缺失率略高但未超过默认 `0.03` 阈值；`channel` 在 `0.1`、`0.2`、`0.5`、`0.6` 超阈值，`mixed` 在 `0.1`、`0.2`、`0.6` 超阈值。当前论文结果应先标记为 legacy missingness protocol 下的结果，不直接作废。
- 验证方式：已运行 `python -m compileall src tests`；已运行 `$env:PYTHONPATH='src'; python -m unimib_missing_fall.audit_missingness --synthetic --samples 256 --rates 0.3 0.6 --kinds point channel mixed --seeds 1 2 --output-dir runs\missingness_audit_smoke`；已运行 `$env:PYTHONPATH='src'; python -m unimib_missing_fall.audit_missingness --output-dir runs\missingness_audit`；当前环境未安装 `pytest`，新增测试通过直接调用测试函数完成验证。
- 剩余风险：尚未修复缺失生成逻辑，也未统一 `evaluate_missingness.py` 与 `analyze_checkpoint.py` 的 seed 规则；下一步建议执行 T12，新增 calibrated 缺失协议并保留 legacy 复现路径，暂不重跑真实三种子实验。
- 完成 T12：已在 `MissingnessConfig` 中新增 `protocol` 字段，默认值为 `legacy`，因此旧配置、旧 checkpoint 和旧 `runs/` 结果语义不变；新增 `calibrated` 协议用于后续重跑。calibrated `channel` 采用按通道独立 dropout，calibrated `mixed` 采用 complement allocation 分配 point/block/channel 组件，使组合后的实际缺失率接近标称 `rate`。
- T12 产物：新增 `configs/unimib_tcn_no_reconstruction_calibrated.yaml` 作为主模型 calibrated 训练入口；`audit_missingness` 新增 `--protocol legacy|calibrated` 参数，并在 CSV/manifest 中记录协议字段；完整 calibrated 审计输出位于 `runs/missingness_audit_calibrated/`。
- 验证方式：已运行 `python -m compileall src tests`；因当前环境未安装 `pytest`，直接调用 `tests/test_missingness.py` 与 `tests/test_audit_missingness.py` 中新增测试函数验证通过；已运行 `$env:PYTHONPATH='src'; python -m unimib_missing_fall.audit_missingness --protocol calibrated --output-dir runs\missingness_audit_calibrated`，所有 `kind/rate` 均未超过默认 `0.03` 阈值；已用 `configs\unimib_tcn_no_reconstruction_calibrated.yaml` 完成 synthetic 1 epoch smoke 训练，输出 `runs\smoke_no_recon_calibrated\best.pt`。
- 剩余风险：尚未统一 `evaluate_missingness.py` 与 `analyze_checkpoint.py` 的 seed 基准；尚未重跑真实三种子实验。下一步建议执行 T13，先解决评估与 per-class 分析的随机缺失样本可追溯性，再决定 calibrated 真实实验重跑范围。
- 完成 T13：已新增 `src/unimib_missing_fall/missingness_seeds.py`，用 `missingness_eval_seed(base_seed, kind, rate)` 为主评估、per-class 分析和 baseline 生成稳定缺失 seed；`evaluate_missingness.py` 与 `analyze_checkpoint.py` 新增 `--missing-seed-base`，默认使用 checkpoint seed，并在输出中记录 `missing_seed_base`、`missing_seed` 和 `protocol`。
- 验证方式：已运行 `python -m compileall src tests`；因当前环境未安装 `pytest`，直接调用 `tests/test_missingness_seeds.py` 中新增测试函数验证通过；已用 `runs\smoke_no_recon_calibrated\best.pt` 分别运行 synthetic `evaluate_missingness` 与 `analyze_checkpoint --missing-kind mixed --missing-rate 0.6`，两者均使用 `missing_seed=406042`，macro-F1 均为 `0.03681035167103279`。
- 剩余风险：尚未完成数据 split 与标准化链路审查；尚未决定是否重跑 calibrated 真实三种子实验。下一步建议执行 T14，先确认 subject split、类别分布和标准化统计量没有数据泄漏。
- 完成 T14：已扩展 `src/unimib_missing_fall/inspect_split.py`，除 class coverage 外新增 `split_group_distribution.csv`、`split_subjects.json` 和 `standardization_summary.json`；已补充 split subject overlap、fall/ADL 分布和 train-only standardization 测试。
- T14 真实审查结果：`runs/split_audit_real/` 显示真实 UniMiB 数据为 `11771` 条、30 名受试者，当前 subject split 为 train/val/test `7365/1994/2412` 条、`19/5/6` 名受试者；train/val/test subject 无交叉，17 个类别在三个 split 中均有样本；fall 比例分别为 train `0.3503`、val `0.3791`、test `0.3549`。
- 验证方式：已运行 `python -m compileall src tests`；因当前环境未安装 `pytest`，直接调用 `tests/test_splits.py` 和 `tests/test_data.py` 中相关测试函数验证通过；已运行 synthetic split 审查到 `runs\split_audit_synthetic\`，并用真实数据运行 `$env:PYTHONPATH='src'; python -m unimib_missing_fall.inspect_split --config configs\unimib_tcn_no_reconstruction_calibrated.yaml --data . --output-dir runs\split_audit_real`。
- 剩余风险：尚未完成指标、聚合和论文表来源审查；尚未决定是否重跑 calibrated 真实三种子实验。下一步建议执行 T15，检查 fall 类集合、聚合键和论文表 trace/manifest。
- 完成 T15：已新增 `tests/test_metrics.py`，确认 fall 类集合为 `FALL_CLASS_IDS = {9, ..., 16}`，`fall_recall` 与 `fall_precision` 按 fall/non-fall 二分类 group 计算；已重构 `aggregate_results.py`，按 `(kind, rate, protocol)` 聚合并输出 `source_count`，避免 legacy 与 calibrated 结果混入同一个均值。
- T15 论文表 trace：`src/unimib_missing_fall/paper_tables.py` 新增 `build_source_trace`，真实生成时写出 `runs/paper_tables/source_trace.json`；该文件记录完整测试主表、鲁棒性表、baseline 表和 class trade-off 表对应的 `test_metrics.json`、`missingness_mean_std.csv`、`baseline_metrics.csv` 与 per-class summary 来源，并明确 baseline 是 single split reference。
- 验证方式：已运行 `python -m compileall src tests`；因当前环境未安装 `pytest`，直接调用 `tests/test_metrics.py`、`tests/test_aggregate_results.py` 和 `tests/test_paper_tables.py` 中相关测试函数验证通过；已重新运行 `$env:PYTHONPATH='src'; python -m unimib_missing_fall.paper_tables --output-dir runs\paper_tables` 并确认 `source_trace.json` 存在；已用 `aggregate_results` 对 `runs\smoke_seed_consistency_eval\missingness_metrics.csv` 做 smoke 聚合，输出包含 `protocol=calibrated` 和 `source_count=1`。
- 剩余风险：审查链路已覆盖缺失协议、seed、split、指标、聚合和论文表 trace；尚未决定是否用 calibrated 协议重跑真实三种子实验。下一步建议执行 T16，先确定最小重跑矩阵和输出目录命名，不直接覆盖旧结果。
- 完成 T16：已新增 `docs/calibrated_rerun_plan.zh-CN.md`，明确 calibrated 真实实验应采用分阶段重跑：先跑 no-reconstruction calibrated seed42 pilot；pilot 稳定后再跑 no-reconstruction、v1 masked TCN、no-mask 三个 TCN 配置的 seeds `35/42/118` 最小正式矩阵；baseline calibrated 仅作为 single split reference；v2 confidence 暂不纳入最小矩阵。
- T16 产物：新增 `configs/unimib_tcn_calibrated.yaml` 与 `configs/unimib_tcn_no_mask_calibrated.yaml`，配合已存在的 `configs/unimib_tcn_no_reconstruction_calibrated.yaml` 构成 calibrated TCN 最小矩阵配置入口；所有输出目录命名固定为 `runs/unimib_real_*_calibrated_seed*` 和 `runs/unimib_real_*_calibrated_3seed_summary`。
- 验证方式：已运行 `python -m compileall src tests`；已用 `configs\unimib_tcn_calibrated.yaml` 和 `configs\unimib_tcn_no_mask_calibrated.yaml` 分别完成 synthetic 1 epoch smoke 训练，输出 `runs\smoke_tcn_calibrated\best.pt` 与 `runs\smoke_tcn_no_mask_calibrated\best.pt`。
- 剩余风险：真实 calibrated 实验尚未启动。下一步建议执行 T17，只跑 no-reconstruction calibrated seed42 pilot 及其完整缺失评估，不直接启动全部三种子矩阵。
- 完成 T17：已运行 no-reconstruction calibrated seed42 真实 pilot 训练，输出 `runs\unimib_real_tcn_no_reconstruction_calibrated_seed42\best.pt`、`history.csv` 和 `test_metrics.json`；已完成完整缺失评估，输出 `runs\unimib_real_tcn_no_reconstruction_calibrated_seed42_eval\missingness_metrics.csv` 与 `.json`。
- T17 关键结果：clean test macro-F1 为 `0.6100`，fall recall 为 `0.9907`；`block 0.6` macro-F1 为 `0.4159`，fall recall 为 `0.9077`；`mixed 0.6` macro-F1 为 `0.4863`，fall recall 为 `0.9498`，`mixed 0.6` 使用 `protocol=calibrated` 和 `missing_seed=406042`。
- 验证方式：训练与评估命令均正常结束；已确认 `best.pt`、`history.csv`、`test_metrics.json`、`missingness_metrics.csv` 均存在；评估 CSV 包含 `protocol`、`missing_seed_base` 和 `missing_seed` 字段。
- 剩余风险：pilot 只是 seed42 单次结果，不能替代三种子正式统计；下一步建议执行 T18，根据 `docs/calibrated_rerun_plan.zh-CN.md` 启动 calibrated 最小正式矩阵，不覆盖 legacy 结果。
- 完成 T18：已完成 no-reconstruction、v1 masked TCN、no-mask 三个 TCN calibrated 配置的 seeds `35/42/118` 真实训练、完整缺失评估和三种子聚合；没有覆盖任何 legacy `runs/` 结果。
- T18 产物：训练目录为 `runs\unimib_real_tcn_no_reconstruction_calibrated_seed35/42/118`、`runs\unimib_real_tcn_calibrated_seed35/42/118`、`runs\unimib_real_tcn_no_mask_calibrated_seed35/42/118`；评估目录为对应 `_eval`；聚合目录为 `runs\unimib_real_tcn_no_reconstruction_calibrated_3seed_summary`、`runs\unimib_real_tcn_calibrated_3seed_summary`、`runs\unimib_real_tcn_no_mask_calibrated_3seed_summary`。
- T18 关键结果：三种子 clean test macro-F1 分别为 no-reconstruction `0.5970 ± 0.0217`、v1 masked TCN `0.5946 ± 0.0394`、no-mask `0.6014 ± 0.0065`；`mixed 0.6` macro-F1 分别为 `0.4898 ± 0.0301`、`0.4720 ± 0.0322`、`0.4468 ± 0.0190`；`block 0.6` macro-F1 分别为 `0.4198 ± 0.0295`、`0.4246 ± 0.0355`、`0.3853 ± 0.0252`。
- 验证方式：已确认三个 summary 目录均包含 `missingness_mean_std.csv` 和 `missingness_mean_std.json`；已运行 `python -m compileall src tests` 通过；评估输出均记录 `protocol=calibrated`、`missing_seed_base` 和 `missing_seed`。
- 剩余风险：calibrated baseline 尚未重跑，当前 calibrated 证据链还缺 single split baseline reference；本轮只生成 TCN 缺失鲁棒性聚合，尚未把 calibrated 结果整合进论文表格或 BSPC 正式稿。下一步建议执行 T19，先重跑 calibrated `logreg` 和 `RF + linear` baseline。

### 2026-05-19

- 完成 T19：已用 `configs\unimib_tcn_no_reconstruction_calibrated.yaml` 重跑 calibrated baseline single split reference，包含 `logreg` 与 `RF + linear` 两个 classifier；输出目录为 `runs\unimib_real_baseline_logreg_calibrated_full` 和 `runs\unimib_real_baseline_rf_calibrated_full`。
- T19 关键结果：`logreg` calibrated baseline 最好 macro-F1 为 `0.1897`（`point 0.6 + linear`），`mixed 0.6 + linear` macro-F1 为 `0.1633`，`block 0.6 + linear` macro-F1 为 `0.1654`；`RF + linear` calibrated baseline 最好 macro-F1 为 `0.5081`（`point 0.4 + linear`），`mixed 0.6 + linear` macro-F1 为 `0.3888`，`block 0.6 + linear` macro-F1 为 `0.3286`，`point 0.6 + linear` macro-F1 为 `0.4928`。
- 验证方式：两个 baseline 命令均正常结束；已确认两个输出目录均包含 `baseline_metrics.csv` 和 `baseline_metrics.json`；输出记录包含 `protocol=calibrated`、`missing_seed` 和 `test_missing_seed`；已运行 `python -m compileall src tests` 通过。
- 剩余风险：baseline 是 single split reference，不能与 TCN 三种子统计写成同级严格比较；calibrated 结果尚未整合进论文表格和 BSPC 正式稿。下一步建议执行 T20，先决定 calibrated 结果如何进入论文证据链，再改表格脚本和正文。
- 完成 T20：已在 `src\unimib_missing_fall\paper_tables.py` 中新增 calibrated 专用表输出，保留原 legacy 四张论文表不变；新表包括 `calibrated_tcn_clean_test`、`calibrated_high_missing_robustness` 和 `calibrated_baseline_comparison`，并同步写入 `runs\paper_tables\source_trace.json`。
- T20 决策：legacy 表保留为原始可复现实验结果；calibrated 表作为缺失协议审查后的敏感性分析或修订版主表候选。正式 BSPC 稿暂不自动覆盖，需先确认是否采用 calibrated 表进入正式稿。
- T20 写作收窄：calibrated 结果下 no-mask clean macro-F1 略高于 no-reconstruction，因此不能写“mask-aware clean test 绝对最优”；no-reconstruction 在 `mixed 0.6` 与 `point 0.6` 上优于 no-mask，并在 `mixed 0.6` 上优于 v1 masked TCN，支持“显式 mask-aware 分类在高缺失尤其 mixed 缺失下更稳”的主张；`block 0.6` 下 v1 masked TCN 略高，必须保留 trade-off。
- 验证方式：已运行 `$env:PYTHONPATH='src'; python -m unimib_missing_fall.paper_tables --synthetic --output-dir runs\smoke_paper_tables_calibrated`、`$env:PYTHONPATH='src'; python -m unimib_missing_fall.paper_tables --output-dir runs\paper_tables`、`python -m compileall src tests`，并直接调用 `tests/test_paper_tables.py` 中相关测试函数验证通过。
- 剩余风险：BSPC LaTeX 正式稿尚未切换到 calibrated 表，英文正文也尚未根据 calibrated 收窄结论重写。下一步建议执行 T21，先更新 BSPC 稿件的表格与叙事，再重新编译预览 PDF。
- 完成 T21：已把 calibrated sensitivity analysis 写入 `docs\paper_latex_elsevier_bspc\main.tex`，新增 `\input{calibrated_tcn_clean_test.tex}`、`\input{calibrated_high_missing_robustness.tex}`、`\input{calibrated_baseline_comparison.tex}`，并同步修订 Abstract、Experimental Setup、Results、Discussion、Limitations 和 Conclusion 的 calibrated 收窄表述。
- T21 产物：已复制 calibrated LaTeX 表片段到 `docs\paper_latex_elsevier_bspc\`；新版预览 PDF 位于 `runs\paper_build_elsevier_bspc\main.pdf` 和 `runs\paper_submission_elsevier_bspc_calibrated\bspc_submission_preview_calibrated.pdf`；新版源码包位于 `runs\paper_submission_elsevier_bspc_calibrated\bspc_source_package_calibrated.zip`。
- 验证方式：使用当前可用 Tectonic `C:\Users\16846\.codex\.tmp\bundled-marketplaces\openai-bundled\plugins\latex\bin\tectonic.exe --outdir runs\paper_build_elsevier_bspc docs\paper_latex_elsevier_bspc\main.tex` 编译成功；已用 `tar -tf runs\paper_submission_elsevier_bspc_calibrated\bspc_source_package_calibrated.zip` 检查源码包包含 legacy 表、calibrated 表、图、参考文献、`elsarticle` 文件和 README。
- 剩余风险：Tectonic 仍有非致命 Fontconfig、Overfull/Underfull hbox warning；旧 `runs\paper_submission_elsevier_bspc\` 下的原 zip/PDF 被系统锁定，未强行覆盖，而是新建 calibrated 修订包目录；该阶段 calibrated per-class/confusion 尚无对应结果，当前 class trade-off 表仍是 legacy-protocol diagnostic。后续已执行 T22，补齐 calibrated no-reconstruction `mixed 0.3/0.6` 三种子 per-class 分析。
- 完成 T22：已补齐 no-reconstruction calibrated 在 `mixed 0.3` 与 `mixed 0.6` 下的 seeds `35/42/118` per-class F1 与 confusion matrix 分析；单 seed 输出目录为 `runs\analysis_no_recon_calibrated_seed35_mixed03`、`runs\analysis_no_recon_calibrated_seed42_mixed03`、`runs\analysis_no_recon_calibrated_seed118_mixed03`、`runs\analysis_no_recon_calibrated_seed35_mixed06`、`runs\analysis_no_recon_calibrated_seed42_mixed06`、`runs\analysis_no_recon_calibrated_seed118_mixed06`。
- T22 聚合产物：`runs\analysis_no_recon_calibrated_mixed03_3seed_summary\per_class_mean_std.csv`、`.json` 和 `runs\analysis_no_recon_calibrated_mixed06_3seed_summary\per_class_mean_std.csv`、`.json`。
- T22 关键结果：calibrated `mixed 0.6` 下 ADL 大动作类仍相对稳定，`running` F1 为 `0.9224 ± 0.0282`，`jumping` F1 为 `0.8114 ± 0.0938`，`walking` F1 为 `0.7911 ± 0.0804`；跌倒细类中 `falling_syncope` F1 为 `0.2446 ± 0.0804`，`falling_left` F1 为 `0.2278 ± 0.0537`，仍是主要低点；`falling_obstacle` F1 为 `0.4892 ± 0.1450`，seed 间波动较大。
- 验证方式：六个 `analyze_checkpoint` 命令均正常结束，输出 `metrics.json`、`per_class_metrics.csv/json` 和 `confusion_matrix.csv/json`；两次 `aggregate_per_class` 聚合均正常结束；已运行 `python -m compileall src tests` 通过。
- 剩余风险：T22 只生成 calibrated per-class 事实证据，当时尚未修改 `paper_tables.py` 的 class trade-off 表，也未把 calibrated trade-off 表接入 BSPC 稿件。后续已执行 T23，以紧凑 sensitivity check 形式新增 calibrated class trade-off 表。
- 完成 T23：已在 `src\unimib_missing_fall\paper_tables.py` 中新增 `calibrated_class_tradeoff` 表，采用 6 行紧凑展示，仅包含 `walking`、`running`、`jumping`、`falling_obstacle`、`falling_syncope`、`falling_left`；该表作为 calibrated class-level sensitivity check，不替代主 aggregate robustness 表，也不替代 legacy class trade-off 可追溯路径。
- T23 产物：`runs\paper_tables\calibrated_class_tradeoff.csv`、`.md`、`runs\paper_tables\latex\calibrated_class_tradeoff.tex`；BSPC 源目录新增 `docs\paper_latex_elsevier_bspc\calibrated_class_tradeoff.tex`，并在 `main.tex` 中以一小段文字和一个 `\input` 接入。
- T23 BSPC 包刷新：已重新编译 `runs\paper_build_elsevier_bspc\main.pdf`，刷新 `runs\paper_submission_elsevier_bspc_calibrated\bspc_submission_preview_calibrated.pdf` 和 `runs\paper_submission_elsevier_bspc_calibrated\bspc_source_package_calibrated.zip`；源码包已包含 `calibrated_class_tradeoff.tex`。
- 验证方式：已运行 `python -m compileall src tests`；直接调用 `tests\test_paper_tables.py` 相关测试函数通过；已重新运行 `paper_tables` 生成 8 张表；已用 Tectonic 编译 BSPC PDF 成功；已用 `tar -tf` 检查 calibrated 源码包内容。
- 剩余风险：Tectonic 仍有非致命 Fontconfig 和 hbox warning；BSPC 投稿元信息仍为空。下一步建议补齐投稿元信息和 Editorial Manager 附加材料。
- 完成 T24：已重新运行 `paper_tables` 和 `paper_figures`，同步 8 个 LaTeX 表片段与 2 个 PDF 图到 `docs\paper_latex_elsevier_bspc\`，重新编译 BSPC PDF，并刷新 calibrated 投稿预览 PDF 与源码 zip。
- T24 归档产物：最终取件路径为 `runs\paper_submission_elsevier_bspc_calibrated\bspc_submission_preview_calibrated.pdf` 和 `runs\paper_submission_elsevier_bspc_calibrated\bspc_source_package_calibrated.zip`；归档检查目录为 `runs\submission_archive_check_2026-05-19\`，包含 PDF 副本、zip 副本、`paper_tables_source_trace.json` 和 `archive_manifest.json`。
- T24 文档产物：新增 `docs\submission_archive_check.zh-CN.md`，记录最终取件路径、源码包内容、校验方式和剩余人工项。
- 验证方式：已运行 `python -m compileall src tests`；Tectonic 编译成功；`tar -tf` 检查投稿 zip 与归档 zip 内容一致；`archive_manifest.json` 记录关键文件 SHA256，且 `runs\paper_build_elsevier_bspc\main.pdf`、投稿预览 PDF 和归档 PDF 的 SHA256 一致。
- 剩余风险：Tectonic 仍有非致命 Fontconfig/Overfull/Underfull hbox warning；投稿元信息和 Editorial Manager 附加材料仍需人工补齐。
