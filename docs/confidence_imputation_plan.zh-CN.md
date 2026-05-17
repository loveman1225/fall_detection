# 置信度补全模型规划

## 当前状态

本文件保留 v2 confidence 的设计记录和风险控制，不再代表当前主路线。完整
3-seed 实验已经完成，`ConfidenceGuidedTCNClassifier` 的 full/no-summary/
no-confidence-loss 版本均未超过 no-reconstruction TCN。后续论文应把 v2 作为
附录消融或 future work，除非重新启动一轮专门优化。

以下内容是 v2 的历史设计方案，可用于解释已完成消融或作为未来改进参考。

## 目标

在当前 `MaskedTCNAutoencoderClassifier` 基础上加入“补全 + confidence”机制。
不强行复刻旧稿 Confidence-Bridge，但保留它最有价值的思想：模型不仅要补全
缺失信号，还要把“补全是否可靠”的信息传递给分类器。

## 推荐模型名称

暂定为 **Confidence-Guided Masked TCN**，代码类名可用
`ConfidenceGuidedTCNClassifier`。

## 模型结构

输入仍为：

- `x_missing`: 缺失位置置零后的 `151 x 3` 加速度序列；
- `mask`: 观测位置为 1、缺失位置为 0 的二值掩码。

新增三个模块：

1. **局部观测先验**
   - 对 `mask` 沿时间维做平均池化，得到 `prior_confidence`。
   - 含义：某个缺失点附近观测越多，该点越容易被可靠补全。
   - 默认 kernel size 设为 `9`，与旧稿一致，后续可消融 `5/9/15`。

2. **可学习置信度头**
   - 输入 `[x_missing, mask, prior_confidence]`。
   - 输出 `confidence_map`，形状为 `151 x 3`，取值限制在 `0-1`。
   - 这个 confidence 不解释为外部校准概率，而解释为“任务内部的补全可靠性/难度代理”。

3. **置信度引导补全头**
   - 模型预测 `x_recon`。
   - 最终补全信号采用硬融合：
     `x_completed = mask * x_missing + (1 - mask) * x_recon`
   - 分类器不直接用 `x_missing`，而用 `x_completed` 加 confidence 摘要。

## 分类端输入

分类器输入建议使用：

- `x_completed` 的 TCN 特征；
- `confidence_map` 的全局统计摘要。

默认 confidence 摘要为每个通道的：

- mean；
- max；
- std。

因此 confidence 摘要维度为 `3 channels x 3 statistics = 9`。

这个设计比把整张 confidence map 全部喂给分类器更稳，也更容易写论文：它体现
“低复杂度可靠性桥接”，同时避免分类器过度依赖局部噪声。

## 损失函数

建议总损失：

```text
L = L_cls + lambda_rec * L_rec + lambda_conf * L_conf
```

默认设置：

- `L_cls`: 17 类交叉熵；
- `L_rec`: 只在缺失位置计算 MSE；
- `L_conf`: 轻量置信度正则。

第一版参数建议：

| 参数 | 默认值 | 说明 |
| --- | ---: | --- |
| `lambda_rec` | `0.2` | 与当前 v1 保持一致，便于公平对比 |
| `lambda_conf` | `0.01` | 先弱约束，避免置信度主导训练 |
| `confidence_prior_kernel` | `9` | 局部 mask 平均池化窗口 |

`L_conf` 第一版不要写得太复杂。建议只鼓励：

- 观测位置 confidence 较高；
- 缺失位置 confidence 不要无条件全高；
- confidence 与局部观测先验不要完全背离。

## 实验对照

为了证明 confidence 有贡献，至少要做这些模型：

| 模型 | 作用 |
| --- | --- |
| v1: Masked TCN Autoencoder | 带 reconstruction loss 的历史基准 |
| v2: Confidence-Guided TCN | 完整方法 |
| v2-no-summary | 有 confidence 补全，但分类端不输入 confidence 摘要 |
| v2-no-confidence-loss | 去掉置信度正则 |
| v2-map-to-classifier | 把完整 confidence map 输入分类器，验证摘要是否更稳 |

## 成功标准

优先看这些结果，并且所有对比都必须使用相同 seeds、相同 split、相同缺失评估
配置：

- 17 类 macro-F1 相比 v1 是否超过随机波动，建议至少达到 `+0.02` 或超过 v1
  对应指标的 `1 std`；
- high missingness，尤其 `block/mixed 0.4-0.6` 下是否提升；
- fall recall 是否保持高水平，不应为了 macro-F1 明显牺牲跌倒召回；
- 参数量和训练时间是否没有夸张增加；
- 去掉 confidence 摘要或 confidence loss 后，性能是否出现可解释下降。

如果 v2 在完整数据上提升不大，但在高缺失率下明显更稳，也可以写成论文贡献。

## 重构计划

这次重构的目标不是一次性把 v2 做大，而是把当前 v1 实验框架整理成能稳定承载
多模型、多消融、多 seed 对比的结构。重构优先级如下。

### 阶段 0：冻结 v1 证据链

在写 v2 代码前，先把当前 v1 的可比基准补齐：

1. 检查 subject-independent split 下 train/val/test 的每类样本覆盖，输出每类计数。
   如果某些类别在测试受试者中样本太少，需要在实验日志中说明。
2. 跑完整传统基线：`zero/mean/linear` 插补 + `logreg/RF`，使用与 v1 相同 split、
   missing kinds 和 missing rates。
3. 跑 v1 消融：
   - `use_mask=false`；
   - `reconstruction_weight=0`；
   - 可选：训练缺失类型从 `mixed` 改为 `point/block/channel`。
4. 聚合所有结果到统一 mean/std 表，先确认 v1 的优势和短板。

这一阶段完成后，v2 的提升才有清晰参照。

### 阶段 1：模型构建接口重构

当前 `train.py` 和 `evaluate_missingness.py` 都直接实例化
`MaskedTCNAutoencoderClassifier`。为了支持 v2，需要先抽出统一模型工厂：

1. 新增 `build_model(config)`，根据 `config["model"]["name"]` 构建模型。
2. `model.name` 默认设为 `masked_tcn`，保持旧配置兼容。
3. 训练脚本、缺失评估脚本和未来聚合脚本都通过同一个工厂创建模型。
4. checkpoint 中继续保存完整 `config`，确保评估端能按训练时的模型类型恢复。
5. 给 `masked_tcn` 工厂路径加 smoke test，确认重构不改变现有 v1 行为。

验收标准：

- 现有 `configs/unimib_tcn.yaml` 不改或只补默认 `model.name` 也能跑通；
- smoke training、missingness evaluation、现有模型单元测试全部通过；
- 旧 v1 checkpoint 的加载策略要么继续兼容，要么在文档中明确需要重新训练。

### 阶段 2：实现 Confidence-Guided TCN 最小版本

新增配置文件 `configs/unimib_confidence_tcn.yaml`，并新增
`ConfidenceGuidedTCNClassifier`。第一版只实现最小闭环：

1. 复用当前 `TemporalBlock`；
2. 输入 `[x_missing, mask, prior_confidence]` 生成 `confidence_map`；
3. 预测 `x_recon`，用
   `x_completed = mask * x_missing + (1 - mask) * x_recon` 硬融合；
4. 用 `x_completed` 提取 TCN 特征；
5. 将 confidence 的 per-channel `mean/max/std` 拼到分类特征；
6. forward 输出至少包含 `logits`、`reconstruction`、`confidence_map`、
   `prior_confidence`。

第一版不要引入完整 confidence map 分类分支，先保证 v2-full 和 v2-no-summary
能通过开关实现。

### 阶段 3：明确 confidence loss

`L_conf` 第一版建议写成可解释的轻量正则，避免 confidence 无约束塌缩：

```text
L_conf =
  observed_weight * mean(mask * (1 - confidence_map)^2)
  + missing_prior_weight * mean((1 - mask) * (confidence_map - prior_confidence)^2)
  + missing_mean_weight * relu(mean((1 - mask) * confidence_map) - target_missing_conf)
```

建议默认值：

| 参数 | 默认值 | 说明 |
| --- | ---: | --- |
| `lambda_conf` | `0.01` | 总 confidence loss 权重 |
| `observed_weight` | `1.0` | 观测位置 confidence 应较高 |
| `missing_prior_weight` | `1.0` | 缺失位置贴近局部观测先验 |
| `missing_mean_weight` | `0.1` | 防止缺失位置 confidence 全高 |
| `target_missing_conf` | `0.8` | 只作为软上界，不解释为校准概率 |

如果训练不稳定，优先把 `lambda_conf` 降到 `0.001`，不要立刻修改模型结构。

### 阶段 4：实验顺序

1. seed 42 synthetic smoke：验证 forward、loss、保存/加载、评估链路。
2. seed 42 真实数据短跑：`3-5` epoch，确认 loss 数值、confidence 分布和指标不爆。
3. seed 42 真实数据完整训练：与 v1 seed 42 对比。
4. 如果 seed 42 在 high missingness 下没有任何改善，先检查 confidence 分布和
   `L_conf`，不要直接跑 3-seed。
5. seed `35, 42, 118` 主实验。
6. 跑 v2 消融：
   - v2-full；
   - v2-no-summary；
   - v2-no-confidence-loss；
   - v2-map-to-classifier，作为可选高成本消融。
7. 对比 v1、v1 消融、传统基线、v2 和 v2 消融的 mean/std 表，再决定论文主模型。

### 阶段 5：风险控制

- 如果 v2 完整数据 macro-F1 没提升，但 `block/mixed 0.4-0.6` 明显优于 v1，
  论文主张应写成“缺失鲁棒性提升”，不要写成全面分类性能提升。
- 如果 confidence 摘要消融不降，说明摘要没有贡献，应回到 v1 或重新设计摘要。
- 如果 confidence map 可视化与缺失区域无关，不能把 confidence 写成可靠性解释，
  只能称为内部辅助特征。
- 如果传统基线接近或超过 v1/v2，需要补充模型容量、训练缺失类型或外部数据集验证。
