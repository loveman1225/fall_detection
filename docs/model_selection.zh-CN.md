# 模型选择讨论

## 推荐主线

当前主模型采用 **显式 mask-aware 的 TCN 分类器**，对应配置为：

```text
configs/unimib_tcn_no_reconstruction.yaml
```

这一路线比“联合重建 + 分类”更稳，因为完整 3-seed 实验已经显示：

1. 显式输入观测 mask 对缺失鲁棒性有帮助；
2. 去掉 reconstruction loss 后，完整测试 macro-F1 和高缺失鲁棒性整体更好；
3. 当前 v2 confidence 设计没有超过 no-reconstruction TCN，不适合作为主模型。

因此论文主线应写成：

```text
显式 mask-aware 时序分类提升缺失信号下的多分类跌倒识别鲁棒性；
重建辅助目标不一定有益，可能与判别目标冲突。
```

## 模型路线比较

| 模型族 | 优点 | 风险 | 在本项目中的角色 |
| --- | --- | --- | --- |
| Mask-aware TCN | 快、稳定，适合 151 点短序列，能直接利用观测掩码 | 部分类别有 trade-off | 当前主模型 |
| 带 reconstruction loss 的 masked TCN | 与缺失补全叙事贴合 | 已验证不如 no-reconstruction，可能削弱分类 | 负向消融/基准 |
| No-mask TCN | 检验 mask 输入价值 | 缺失条件下信息利用不足 | 消融 |
| Confidence-Guided TCN | 有可靠性桥接叙事 | 当前 full/no-summary/no-confidence-loss 均未超过主候选 | 附录消融或 future work |
| 传统 baseline | 解释模型是否真的优于简单方法 | `logreg` 较弱，`RF + linear` 仍未超过 TCN | 对比基线 |
| Transformer/Mamba/扩散补全 | 可作为扩展 | 调参成本高，容易偏离当前证据链 | 暂不作为主线 |

## 当前选择

默认写作和后续实验应围绕 `MaskedTCNAutoencoderClassifier` 在
`reconstruction_weight: 0.0` 下的分类版本展开：

- 输入：不完整加速度序列和二值观测掩码；
- 编码器：残差空洞 TCN block；
- 分类器：时序特征池化后接线性分类层；
- 损失：17 类交叉熵分类损失；
- 对照：原始 reconstruction 版本、no-mask 消融、v2 confidence 消融和传统 baseline。

注意：虽然代码类名仍含 `AutoencoderClassifier`，但当前主配置不会启用重建损失。
论文和文档中不要把“重建辅助目标提升鲁棒性”写成主结论。
