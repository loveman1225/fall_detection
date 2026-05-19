# 中文论文主线草稿

本文档用于沉淀当前可投稿论文的中文主线。当前版本已经把自动汇总出的论文表格纳入正文草稿；英文摘要、标题和图表说明等中文版本稳定后再同步。

## 暂定题目

缺失 IMU 信号下基于显式掩码感知时序分类的多类别跌倒识别

## 摘要草稿

可穿戴惯性传感器在跌倒识别中具有部署便利、隐私友好和连续监测等优势，但真实场景下的 IMU 信号常受到随机采样缺失、连续片段丢失、通道失效和混合缺失的影响。已有跌倒识别方法多在完整信号上训练和评估，难以反映缺失信号条件下的多类别识别鲁棒性。本文以 UniMiB-SHAR 为实验对象，构建 point、block、channel 和 mixed 四类缺失机制下的评估流程，研究显式观测掩码对时序分类模型的作用。实验表明，去除重建辅助目标后的 Mask-aware TCN Classifier 在完整测试集上取得 `0.6291 ± 0.0129` 的 macro-F1，高于原始 masked TCN、no-mask 消融、confidence-guided 模型及传统 baseline；在 `block 0.6` 和 `mixed 0.6` 高缺失率下也保持更好的 macro-F1。进一步的 per-class 分析显示，该模型提升了整体多分类鲁棒性，但在 `falling_syncope`、`falling_left` 和 `falling_obstacle` 等跌倒细类上仍存在 trade-off。结果说明，显式 mask-aware 时序分类有助于缺失 IMU 信号下的多类别跌倒识别，而重建辅助目标在当前任务中不一定有益，可能与判别目标发生冲突。

## 研究问题与动机

可穿戴 IMU 跌倒识别在真实部署中容易遇到点状噪声、连续片段丢失、通道失效和混合缺失等问题。若模型只在完整信号上训练和评估，测试结果可能高估真实应用中的可靠性。另一方面，跌倒识别不仅是“跌倒/非跌倒”的二分类问题；在 UniMiB-SHAR 这类数据集中，不同跌倒方向、障碍物跌倒、晕厥式跌倒和保护性跌倒等细类之间存在相似冲击模式，缺失信号会进一步放大类别混淆。

本文聚焦 UniMiB-SHAR 多类别人体活动与跌倒识别任务，研究显式输入观测掩码是否能提升缺失信号下的时序分类鲁棒性。当前论文主线不再强调“重建 + 分类”的联合自编码框架，而是强调 **Mask-aware TCN Classifier**：模型直接使用标准化 IMU 序列及其观测掩码进行判别学习。

## 方法概述

主模型采用缺失感知 TCN 分类器。输入由 IMU 三轴时间序列和对应观测 mask 组成，mask 显式标记每个时间点、每个通道是否被观测。模型通过时序卷积提取局部与长程动态特征，并输出 17 类活动/跌倒类别。

当前主候选配置为：

```text
configs/unimib_tcn_no_reconstruction.yaml
```

该配置去掉 reconstruction auxiliary loss，只保留分类目标。实验结果显示，在当前任务中，去掉重建辅助目标后完整测试集 macro-F1 和高缺失鲁棒性均提升，说明重建目标不一定服务于判别目标，二者可能存在任务冲突。

本文比较的模型和消融包括：

- `v1 masked TCN`：原始 masked TCN，包含 reconstruction auxiliary loss；
- `v1 no-mask`：去掉 mask 输入的消融，用于检验显式观测掩码的价值；
- `v1 no-reconstruction`：当前主模型，只保留分类损失；
- `v2 confidence full`：confidence-guided TCN 完整版本；
- `v2 no-summary`：去掉 confidence summary 的 v2 消融；
- `v2 no-confidence-loss`：去掉 confidence loss 的 v2 消融；
- `logreg` 与 `RF + linear`：传统插补加浅层分类 baseline。

## 实验设置

数据集使用 UniMiB-SHAR 本地双文件格式：

```text
adl_extractedUniMiB.mat
fall_extractedUniMiB.mat
```

当前读取后的数据规模为 `11771 x 151 x 3`，包含 17 个类别和 30 名受试者。实验采用受试者分组划分，报告 seed 35、42、118 三种子的 mean/std。

缺失机制包括：

- `point`：随机点缺失；
- `block`：连续时间块缺失；
- `channel`：传感器通道缺失；
- `mixed`：混合缺失。

主要指标包括 `accuracy`、`balanced_accuracy`、`macro_f1`、`weighted_f1`、`fall_recall` 和 `fall_precision`。论文主指标建议使用 `macro_f1`，因为它更能反映 17 类多分类任务中少数跌倒细类的表现。

论文表格已由脚本自动汇总到：

```text
runs/paper_tables/
```

论文图已由脚本自动生成到：

```text
runs/paper_figures/
```

英文 LaTeX 草稿已生成并编译通过：

```text
docs/paper_latex/main.tex
docs/paper_latex/references.bib
runs/paper_build/main.pdf
```

## 结果与分析

### 完整测试结果

表 1 展示完整测试集上的三种子结果。no-reconstruction 是当前最强候选，其 macro-F1 为 `0.6291 ± 0.0129`，高于 v1 masked TCN 的 `0.6090 ± 0.0170`，也高于 v2 confidence full 的 `0.5954 ± 0.0145`。no-mask 消融的 macro-F1 为 `0.5984 ± 0.0166`，低于使用显式 mask 的主模型，说明观测掩码为分类器提供了有效的缺失模式信息。

**表 1 完整测试集主结果**

| model_id | model | evaluation | accuracy | balanced_accuracy | macro_f1 | weighted_f1 | fall_recall | fall_precision | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| v1_masked_tcn | v1 masked TCN | clean test | 0.7314 ± 0.0217 | 0.6097 ± 0.0229 | 0.6090 ± 0.0170 | 0.7311 ± 0.0230 | 0.9826 ± 0.0032 | 0.9698 ± 0.0220 | 3 seeds: 35/42/118 |
| v1_no_mask | v1 no-mask | clean test | 0.7274 ± 0.0097 | 0.6022 ± 0.0139 | 0.5984 ± 0.0166 | 0.7267 ± 0.0066 | 0.9703 ± 0.0118 | 0.9734 ± 0.0091 | 3 seeds: 35/42/118 |
| v1_no_reconstruction | v1 no-reconstruction | clean test | 0.7465 ± 0.0133 | 0.6339 ± 0.0120 | 0.6291 ± 0.0129 | 0.7481 ± 0.0144 | 0.9792 ± 0.0107 | 0.9740 ± 0.0099 | 3 seeds: 35/42/118 |
| v2_confidence_full | v2 confidence full | clean test | 0.7262 ± 0.0244 | 0.6014 ± 0.0218 | 0.5954 ± 0.0145 | 0.7232 ± 0.0260 | 0.9782 ± 0.0081 | 0.9852 ± 0.0106 | 3 seeds: 35/42/118 |
| v2_no_summary | v2 no-summary | clean test | 0.7223 ± 0.0203 | 0.6024 ± 0.0156 | 0.5988 ± 0.0104 | 0.7218 ± 0.0219 | 0.9843 ± 0.0099 | 0.9670 ± 0.0203 | 3 seeds: 35/42/118 |
| v2_no_confidence_loss | v2 no-confidence-loss | clean test | 0.7349 ± 0.0270 | 0.6159 ± 0.0310 | 0.6095 ± 0.0317 | 0.7321 ± 0.0299 | 0.9814 ± 0.0119 | 0.9756 ± 0.0156 | 3 seeds: 35/42/118 |
| logreg | logreg | best missingness setting | 0.2334 | 0.1851 | 0.1819 | 0.2154 | 0.6355 | 0.6783 | point 0.6 with linear imputation; not clean-test comparable. |
| rf_linear | RF + linear | best missingness setting | 0.6057 | 0.5004 | 0.5041 | 0.5879 | 0.9579 | 0.9502 | point 0.2 with linear imputation; not clean-test comparable. |

表 1 中 baseline 行为最佳缺失设置下的单次评估，不是 clean test 的三种子 mean/std，因此只作为量级参考。核心模型选择应以 TCN 系列的三种子完整测试结果和缺失评估为准。

### 高缺失鲁棒性

表 2 展示 `block 0.6` 和 `mixed 0.6` 两个高缺失场景。no-reconstruction 在两种场景下均取得最高 macro-F1：`block 0.6` 为 `0.4402 ± 0.0431`，`mixed 0.6` 为 `0.5701 ± 0.0330`。这说明去掉重建目标后，模型在严重缺失条件下仍能保持更好的整体多分类性能。

**表 2 高缺失率下的鲁棒性结果**

| model_id | model | block_0.6_macro_f1 | mixed_0.6_macro_f1 | block_0.6_fall_recall | mixed_0.6_fall_recall |
| --- | --- | --- | --- | --- | --- |
| v1_masked_tcn | v1 masked TCN | 0.3982 ± 0.0085 | 0.5321 ± 0.0262 | 0.9152 ± 0.0268 | 0.9653 ± 0.0045 |
| v1_no_mask | v1 no-mask | 0.3816 ± 0.0149 | 0.5179 ± 0.0011 | 0.7937 ± 0.0678 | 0.9120 ± 0.0166 |
| v1_no_reconstruction | v1 no-reconstruction | 0.4402 ± 0.0431 | 0.5701 ± 0.0330 | 0.8558 ± 0.0053 | 0.9641 ± 0.0073 |
| v2_confidence_full | v2 confidence full | 0.3978 ± 0.0178 | 0.5267 ± 0.0241 | 0.8486 ± 0.0212 | 0.9601 ± 0.0096 |
| v2_no_summary | v2 no-summary | 0.3770 ± 0.0076 | 0.5223 ± 0.0224 | 0.8365 ± 0.0283 | 0.9497 ± 0.0193 |
| v2_no_confidence_loss | v2 no-confidence-loss | 0.3955 ± 0.0157 | 0.5299 ± 0.0358 | 0.8529 ± 0.0565 | 0.9536 ± 0.0221 |

需要注意的是，no-reconstruction 的 `block 0.6` fall recall 为 `0.8558 ± 0.0053`，低于 v1 masked TCN 的 `0.9152 ± 0.0268`。因此，论文不能把结果表述为“所有指标全面提升”。更稳妥的结论是：no-reconstruction 提升了整体 macro-F1 和 mixed 高缺失鲁棒性，但在部分高缺失场景中牺牲了一定跌倒召回。

### Baseline 对比

表 3 展示传统 baseline 与主模型的对比。logistic regression 的最佳 macro-F1 仅为 `0.1819`，说明线性模型难以处理缺失 IMU 多类别跌倒识别。Random Forest 配合 linear imputation 的最佳 macro-F1 为 `0.5041`，明显优于 logreg，但仍低于 no-reconstruction TCN 的完整测试 macro-F1，也低于主模型在 `mixed 0.6` 下的 `0.5701 ± 0.0330`。

**表 3 传统 baseline 对比**

| baseline | best_setting | best_macro_f1 | point_0.6_linear_macro_f1 | block_0.6_linear_macro_f1 | mixed_0.6_linear_macro_f1 | note |
| --- | --- | --- | --- | --- | --- | --- |
| logreg | point 0.6 linear | 0.1819 | 0.1819 | 0.1525 | 0.1540 | Baseline rows are single split evaluations, not 3-seed mean/std. |
| RF + linear | point 0.2 linear | 0.5041 | 0.4927 | 0.3050 | 0.3903 | Baseline rows are single split evaluations, not 3-seed mean/std. |
| Mask-aware TCN no-reconstruction | clean test, 3 seeds | 0.6291 ± 0.0129 | not applicable | 0.4402 ± 0.0431 | 0.5701 ± 0.0330 | Reference main model; high-missingness cells are 3-seed mean/std. |

该结果支持本文采用时序卷积模型的必要性。传统插补加浅层分类器能够提供可解释的参考下界，但难以充分利用多轴 IMU 的局部动态形态、跨通道关系和缺失模式信息。

### Calibrated 缺失协议敏感性分析

后续审查发现，legacy 缺失协议中的 `channel` 与 `mixed` 实际缺失率在部分标称缺失率下偏离较大。因此，项目保留 legacy 结果作为原始可复现实验，同时新增 calibrated 缺失协议作为敏感性分析，不直接覆盖当前 BSPC 投稿稿中的 legacy 表。calibrated 协议下，`channel` 采用按通道独立 dropout，`mixed` 采用 complement allocation，使实际缺失率更接近标称 `rate`。

**表 5 calibrated clean-test TCN 结果**

| model_id | model | evaluation | accuracy | balanced_accuracy | macro_f1 | weighted_f1 | fall_recall | fall_precision | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| calibrated_no_reconstruction | no-reconstruction calibrated | clean test | 0.7217 ± 0.0177 | 0.5995 ± 0.0221 | 0.5970 ± 0.0217 | 0.7212 ± 0.0197 | 0.9775 ± 0.0114 | 0.9723 ± 0.0002 | 3 seeds: 35/42/118; calibrated protocol. |
| calibrated_v1_masked_tcn | v1 masked TCN calibrated | clean test | 0.7219 ± 0.0285 | 0.5980 ± 0.0389 | 0.5946 ± 0.0394 | 0.7178 ± 0.0282 | 0.9710 ± 0.0080 | 0.9719 ± 0.0106 | 3 seeds: 35/42/118; calibrated protocol. |
| calibrated_no_mask | no-mask calibrated | clean test | 0.7333 ± 0.0117 | 0.6083 ± 0.0117 | 0.6014 ± 0.0065 | 0.7280 ± 0.0101 | 0.9652 ± 0.0162 | 0.9784 ± 0.0048 | 3 seeds: 35/42/118; calibrated protocol. |

**表 6 calibrated 高缺失鲁棒性结果**

| model_id | model | mixed_0.6_macro_f1 | block_0.6_macro_f1 | point_0.6_macro_f1 | mixed_0.6_fall_recall | block_0.6_fall_recall | point_0.6_fall_recall |
| --- | --- | --- | --- | --- | --- | --- | --- |
| calibrated_no_reconstruction | no-reconstruction calibrated | 0.4898 ± 0.0301 | 0.4198 ± 0.0295 | 0.4895 ± 0.0352 | 0.9322 ± 0.0196 | 0.8846 ± 0.0217 | 0.9507 ± 0.0462 |
| calibrated_v1_masked_tcn | v1 masked TCN calibrated | 0.4720 ± 0.0322 | 0.4246 ± 0.0355 | 0.4641 ± 0.0481 | 0.8922 ± 0.0413 | 0.8388 ± 0.0839 | 0.9423 ± 0.0533 |
| calibrated_no_mask | no-mask calibrated | 0.4468 ± 0.0190 | 0.3853 ± 0.0252 | 0.3606 ± 0.0308 | 0.8323 ± 0.0877 | 0.7774 ± 0.0586 | 0.7451 ± 0.2196 |

**表 7 calibrated baseline single split reference**

| baseline | best_setting | best_macro_f1 | mixed_0.6_linear_macro_f1 | block_0.6_linear_macro_f1 | point_0.6_linear_macro_f1 | note |
| --- | --- | --- | --- | --- | --- | --- |
| logreg calibrated | point 0.6 linear | 0.1897 | 0.1633 | 0.1654 | 0.1897 | Single split calibrated baseline reference, not 3-seed mean/std. |
| RF + linear calibrated | point 0.4 linear | 0.5081 | 0.3888 | 0.3286 | 0.4928 | Single split calibrated baseline reference, not 3-seed mean/std. |
| no-reconstruction calibrated TCN | clean test, 3 seeds | 0.5970 ± 0.0217 | 0.4898 ± 0.0301 | 0.4198 ± 0.0295 | 0.4895 ± 0.0352 | Reference calibrated TCN; high-missingness cells are 3-seed mean/std. |

calibrated 结果使论文叙事需要更克制：no-mask 在 clean test 上的 macro-F1 为 `0.6014 ± 0.0065`，略高于 no-reconstruction calibrated 的 `0.5970 ± 0.0217`，因此不能把 calibrated 结果表述为 mask-aware 在 clean test 上绝对最优。但在高缺失鲁棒性上，no-reconstruction calibrated 在 `mixed 0.6` 下最高，macro-F1 为 `0.4898 ± 0.0301`，高于 v1 masked TCN 的 `0.4720 ± 0.0322` 和 no-mask 的 `0.4468 ± 0.0190`；在 `point 0.6` 下也明显高于 no-mask。`block 0.6` 的最高 macro-F1 是 v1 masked TCN 的 `0.4246 ± 0.0355`，no-reconstruction calibrated 为 `0.4198 ± 0.0295`，两者接近。

因此 calibrated 敏感性分析支持更窄但更可靠的结论：显式 mask-aware TCN 在高缺失，尤其 mixed 缺失下比 no-mask 更稳；去掉重建目标在 calibrated mixed 高缺失下仍保持优势，但不应写成所有协议、所有指标上全面领先。calibrated baseline 仍显示传统方法较弱，`RF + linear` 在 `mixed 0.6` 下 macro-F1 为 `0.3888`，低于 no-reconstruction calibrated TCN 的 `0.4898 ± 0.0301`。

### 关键类别 trade-off

表 4 展示 no-reconstruction 主模型在 `mixed 0.3` 和 `mixed 0.6` 下的关键类别表现。ADL 类别中，`walking`、`running`、`jumping` 和 `going_down` 在 `mixed 0.6` 下仍保持较高 F1，说明主模型对多数常见日常活动具有较强稳定性。相比之下，部分跌倒细类仍明显较弱，尤其是 `falling_syncope`、`falling_left` 和 `falling_obstacle`。

**表 4 关键类别 trade-off**

| class_id | class_name | group | mixed_0.3_f1 | mixed_0.6_f1 | mixed_0.6_recall | paper_role |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | walking | adl | 0.9543 ± 0.0259 | 0.8967 ± 0.0263 | 0.9207 ± 0.0410 | 高缺失下保持较稳的 ADL 类 |
| 3 | running | adl | 0.9766 ± 0.0185 | 0.9513 ± 0.0088 | 0.9208 ± 0.0119 | 高缺失下保持较稳的 ADL 类 |
| 4 | going_up | adl | 0.8781 ± 0.0191 | 0.8065 ± 0.0306 | 0.7429 ± 0.0604 | 高缺失下保持较稳的 ADL 类 |
| 5 | jumping | adl | 0.9594 ± 0.0342 | 0.8871 ± 0.0643 | 0.9049 ± 0.0540 | 高缺失下保持较稳的 ADL 类 |
| 6 | going_down | adl | 0.9082 ± 0.0447 | 0.8531 ± 0.0482 | 0.8991 ± 0.0618 | 高缺失下保持较稳的 ADL 类 |
| 12 | falling_obstacle | fall | 0.6418 ± 0.0905 | 0.5540 ± 0.0576 | 0.5677 ± 0.2206 | 重点解释的下降或不稳定跌倒细类 |
| 15 | falling_syncope | fall | 0.3103 ± 0.0630 | 0.2542 ± 0.0402 | 0.2630 ± 0.0677 | 重点解释的下降或不稳定跌倒细类 |
| 16 | falling_left | fall | 0.4036 ± 0.0334 | 0.2989 ± 0.0486 | 0.2810 ± 0.0585 | 重点解释的下降或不稳定跌倒细类 |
| 13 | falling_protection | fall | 0.4372 ± 0.1097 | 0.3369 ± 0.1569 | 0.3293 ± 0.1950 | 高缺失下较弱跌倒细类 |
| 10 | falling_right | fall | 0.4440 ± 0.0365 | 0.3608 ± 0.0172 | 0.4133 ± 0.0541 | 高缺失下较弱跌倒细类 |

这些结果提示，主模型的优势主要体现在整体 macro-F1 和多数类别稳定性上，而不是所有跌倒细类的同步提升。`falling_syncope` 与 `falling_left` 的 recall 在高缺失下较低，说明相关动作片段可能缺少足够稳定的判别性模式；`falling_obstacle` 的 recall 标准差较大，说明该类对数据划分和随机种子更敏感。论文中应把这些类别作为限制和后续改进方向，而不是弱化或隐藏。

## 讨论

当前实验说明，重建辅助目标并不一定改善缺失信号分类。可能原因是，重建目标倾向于恢复输入信号的局部形态，而分类目标更关注区分类别的判别性特征。当缺失较严重且类别细粒度差异较小时，重建损失可能把模型容量分配到不直接服务分类的信号恢复上，从而削弱判别学习。no-reconstruction 的结果并不意味着重建任务在所有缺失信号问题中无效，而是说明在当前 UniMiB-SHAR 多类别跌倒识别设置下，判别目标应优先于信号恢复目标。

v2 confidence 模型提供了一个有价值的探索方向，但当前 full 版本没有超过 no-reconstruction。消融结果还显示 confidence summary 贡献有限，confidence loss 可能拖累训练。因此，v2 confidence 当前更适合作为附录消融或 future work，而不是论文主模型。

本文仍存在限制。第一，当前证据主要来自 UniMiB-SHAR，一个数据集上的结论需要在更多公开 IMU 跌倒数据集上进一步验证。第二，baseline 为传统插补加分类器，尚未包含更多现代缺失时序建模方法。第三，高缺失下部分类别的 recall 仍较低，说明模型对细粒度跌倒动作的鲁棒识别仍有提升空间。

## 当前贡献表述

建议论文贡献写成：

1. 构建了面向 UniMiB-SHAR 的缺失 IMU 信号多类别跌倒识别实验框架，覆盖 point、block、channel 和 mixed 多种缺失机制。
2. 验证了显式 mask-aware TCN 分类器在缺失信号场景下优于 no-mask 消融和传统 baseline。
3. 通过 no-reconstruction 消融发现，重建辅助目标在当前任务中不一定有益，可能与分类判别目标存在冲突。
4. 通过三种子 per-class 分析揭示了整体鲁棒性提升与部分跌倒细类退化之间的 trade-off。

## 下一步写作任务

1. 当前通用 `article` 英文稿已作为母版保留；Elsevier BSPC 第一正式投稿版已生成到 `docs/paper_latex_elsevier_bspc/`。
2. BSPC 投稿源码包已生成到 `runs/paper_submission_elsevier_bspc/bspc_source_package.zip`；元信息按用户要求暂留占位。
3. 后续需要用户提供作者姓名、单位、通讯作者邮箱、基金信息、利益冲突声明和数据可用性说明，或明确要求先生成声明/cover letter 占位文件。
4. 如果 BSPC 投稿系统要求 highlights、cover letter、graphical abstract 或 declaration 文件，应新增对应写作任务。
5. 正式提交前再次审查所有“提升”表述，确保不掩盖 `falling_syncope`、`falling_left`、`falling_obstacle` 等类别 trade-off。
