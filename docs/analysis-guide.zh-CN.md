# 研究详情与补充结果

[README](../README.zh-CN.md) · [面板数据](panel-guide.zh-CN.md) · [运行命令](native-commands.zh-CN.md)

图 1、2 展示 论文原图。公开命令重绘图 2。图 3 链接到选例示意图，重绘病例图需要获准使用的影像和掩膜。

每位患者为每个模型贡献一次留出预测。跨患者池化的组件计数与患者平均精确率／召回率是不同的汇总方式。

## 分析细节

脚本从已保存的评分复算统计量。病例图重绘另需授权输入。

| 图表或分析 | 怎样比较 | 代码与依据 |
| --- | --- | --- |
| 掩膜重叠 | 比较配对 Dice 评分 | [reproduce.py](../scripts/reproduce.py) · [SGMF_UNet_Full_Modality_Metrics.csv](../data/panels/SGMF_UNet_Full_Modality_Metrics.csv) |
| 序列移除 | 对照不同序列组合 | [reproduce.py](../scripts/reproduce.py) · [SGMF_UNet_Sequence_Removal_Metrics.csv](../data/panels/SGMF_UNet_Sequence_Removal_Metrics.csv) |
| 病灶检出 | 按病灶组件大小统计命中数 | [component_patient_counts.csv](../data/panels/posthoc/component_patient_counts.csv) · [component_summary.csv](../data/panels/posthoc/component_summary.csv) |
| 病例划分 | 检查训练与测试病例是否重叠 | [check_release.py](../scripts/check_release.py) · [SGMF_UNet_Training_Partitions.csv](../data/panels/SGMF_UNet_Training_Partitions.csv) |

图 1 和图 2 使用论文原图。图 3 仅展示选例方案，临床影像和掩膜未收录。本版补充材料 S1 是训练记录表，旧版辅助监督示意图单列。

## 依据与限制

| 分析 | 输入 | 输出 |
| --- | --- | --- |
| 冻结评分 | 保存的患者–模型评分与组件计数 | Bootstrap 汇总、原有 29 项次要检验家族、事后配对效应和 F1 分解 |
| 模型检查 | 生成张量与论文通道宽度的模型 | 张量形状、可用序列掩蔽和软件测试 |
| 掩膜评分 | 自行提供的同网格二值预测及参考掩膜 | 原始重叠、边界和组件指标 |

评分路径使用固定预测，不训练模型、不重新推理。重新评分需获准使用同一原始网格上的预测掩膜与参考掩膜。请在受控目录中处理这些文件。本仓库未提供原始拟合检查点，也未提供历史预处理／训练的一键流程。更长训练预算的权重不能替代产生这些评分的拟合模型。详见[复现范围](../docs/reproduction.md)。

[研究方法](../docs/methods.md) · [复现说明](../docs/reproduction.md) · [数据来源](../docs/data-availability.md) · [下载](../DOWNLOADS.md)

## 来源、引用与许可

[文件清单](https://github.com/M0M0KO/SGMF-UNet/blob/v0.1.0/provenance/release_manifest.json)记录了[原始发布快照](https://github.com/M0M0KO/SGMF-UNet/tree/v0.1.0)中的文件。

Ye Nan, Yulin Li, Xinyu Gao, Kai Wang, Yanping Zhu, Jiatao Yan and Dingyi Lin. *SGMF-UNet: spatially guided multimodal feature fusion for ischaemic stroke lesion segmentation*.

请注明实际使用的软件版本。如有论文 DOI，请一并引用。

[衍生数据与第三方材料的适用条款](../data/LICENSE.md)

代码和项目文档采用 [MIT 许可证](../LICENSE)。原始 ISLES 材料保留提供方的 CC BY 4.0 条款。软件许可不授予这些材料的使用权。详见[第三方说明](../docs/third-party-notices.md)。
