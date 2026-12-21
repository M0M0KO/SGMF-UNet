# SGMF-UNet：多模态MRI卒中病灶分割

[![Release checks](https://img.shields.io/github/actions/workflow/status/M0M0KO/SGMF-UNet/checks.yml?style=flat)](https://github.com/M0M0KO/SGMF-UNet/actions/workflows/checks.yml)
[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=flat)](#快速上手)
[![Release](https://img.shields.io/github/v/release/M0M0KO/SGMF-UNet?style=flat)](https://github.com/M0M0KO/SGMF-UNet/releases)
[![License](https://img.shields.io/badge/license-MIT-22863a?style=flat)](LICENSE)
[![Repository size](https://img.shields.io/github/repo-size/M0M0KO/SGMF-UNet?style=flat)](https://github.com/M0M0KO/SGMF-UNet)
[![Stars](https://img.shields.io/github/stars/M0M0KO/SGMF-UNet?style=flat)](https://github.com/M0M0KO/SGMF-UNet/stargazers)
[![Forks](https://img.shields.io/github/forks/M0M0KO/SGMF-UNet?style=flat)](https://github.com/M0M0KO/SGMF-UNet/forks)

[English](README.md) · [复现](docs/reproduction.md) · [方法](docs/methods.md) · [数据](docs/data-availability.md)

本仓库提供以下文稿的配套代码和材料。

**SGMF-UNet: spatially guided multimodal feature fusion for ischaemic stroke lesion segmentation**

[Ye Nan, Yulin Li, Xinyu Gao, Kai Wang, Yanping Zhu, Jiatao Yan, Dingyi Lin](CITATION.cff)

## 研究概述

我们用 ISLES 2022 数据检验融合 DWI、ADC 和 FLAIR 对卒中病灶分割的影响。SGMF-UNet 的平均 Dice 高于 SwinUNETR。我们还单独评价了模型检出分散病灶的能力。

SGMF-UNet采用三个序列独立分支和一个五尺度共享编码器–解码器。逐体素模态加权形成局部上下文，由病灶标注监督的空间引导图则参与生成作用于共享特征的空间分辨通道门控。

研究使用250例有标注的ISLES 2022病例，进行五折交叉验证。每个外层折留出50例用于测试，其余200例分为150例训练和50例验证，用于选择训练轮数。随后，各模型按选定轮数在全部200例开发病例上重新训练，并在留出的测试病例上评估。四种架构均完成全部五个外层折的评估，训练轮数上限统一为22轮。[复现说明](docs/reproduction.md#executed-cross-validation-design)解释了归档内折设置与每个外层折内单次训练—验证划分的对应关系。

## 主要发现

- 折外平均Dice为 **0.726**（95%置信区间：0.698至0.752）。相对SwinUNETR，配对Dice提高 **0.029**（0.020至0.039）。
- 完整输入相对仅保留DWI，患者平均病灶精确率提高 **0.353**（0.318至0.388）。患者级对称F1分解描述精确率与召回率的数值贡献，不代表影像学机制。
- 完整输入命中了小于5 mL的 **2,950个参考组件中的1,029个**，DWI单独输入命中 **1,040个**。整体重叠和病灶F1提高，并未转化为更多小组件命中。

每位患者为每个模型贡献一次留出预测。跨患者池化的组件计数与患者平均精确率／召回率是不同的汇总方式。

## 快速上手

### 环境与命令

在仓库根目录使用Python 3.11或3.12：

```bash
python -m pip install -r requirements.txt
python scripts/check_release.py
python scripts/reproduce.py --output-root outputs/reproduction
```

### 预期输出

重新计算的统计结果和`verification.json`写入`outputs/reproduction/`。模型与软件检查使用：

```bash
python examples/model_smoke.py
python -m unittest discover -s tests -v
```

模型示例使用随机输入和随机初始化权重，检查输出形状、可用序列掩蔽及 **39,842,462个**可训练参数。历史训练依赖和独立的发布核查环境见[复现说明](docs/reproduction.md)。

## 图表与分析

[分析指南](docs/reproduction.md) · 该流程复算统计量，不重绘论文图。

| 图号或分析 | 图件、代码或方法 | 来源 |
| --- | --- | --- |
| Dice | [reproduce.py](scripts/reproduce.py) | [source_tables](source_tables/) |
| ISLES | [check_release.py](scripts/check_release.py) | [SGMF_UNet_Training_Partitions.csv](source_tables/SGMF_UNet_Training_Partitions.csv) |

## 复现范围

| 路径 | 输入 | 输出 |
| --- | --- | --- |
| 冻结评分 | 保存的患者–模型评分与组件计数 | Bootstrap汇总、原有29项次要检验家族、事后配对效应和F1分解 |
| 模型检查 | 生成张量与论文通道宽度的模型 | 张量形状、可用序列掩蔽和软件测试 |
| 掩膜评分 | 自行提供的同网格二值预测及参考掩膜 | 原始重叠、边界和组件指标 |

评分路径使用固定预测，不训练模型、不重新推理。原始网格上的预测掩膜保留在投稿补充数据中。本仓库未提供原始拟合检查点，也未提供历史预处理／训练的一键流程。更长训练预算的权重不能替代产生这些评分的拟合模型。详见[复现范围](docs/reproduction.md)。

## 仓库结构

| 路径 | 内容 |
| --- | --- |
| `sgmf_unet/` | 模型、损失、评价和统计组件 |
| `scripts/` | 发布检查与冻结结果复核 |
| `configs/` | 归档设置与论文实际执行约定 |
| `source_tables/` | 冻结患者评分、公开病例划分与组件计数 |
| `provenance/` | 来源记录、20份轮数选择汇总与文件清单 |
| `docs/` | 方法、复现、数据访问和第三方说明 |
| `examples/` | 随机输入模型检查 |
| `tests/` | 软件与执行约定检查 |
| `environment/` | 历史训练依赖与发布核查环境 |

## 数据获取

原始MRI与标注请从[ISLES 2022 Zenodo记录7153326](https://doi.org/10.5281/zenodo.7153326)获取。本仓库不分发原始影像、参考掩膜、拟合检查点或稿件文件。评分与划分文件保留的是公开ISLES编号，不是医院身份映射。数据派生材料保留适用的来源条款和署名要求。详见[数据可用性](docs/data-availability.md)。

## 引用

Ye Nan, Yulin Li, Xinyu Gao, Kai Wang, Yanping Zhu, Jiatao Yan and Dingyi Lin. *SGMF-UNet: spatially guided multimodal feature fusion for ischaemic stroke lesion segmentation*. 配套论文稿件。

**正式发表信息：** 期刊、年份、文章编号、DOI和出版社链接将在发表后补入本节，并同步至英文README及[CITATION.cff](CITATION.cff)中的优先论文引用。

仓库：<https://github.com/M0M0KO/SGMF-UNet>。引用代码时，请提供实际使用的提交或版本；初始公开版本为[v0.1.0](https://github.com/M0M0KO/SGMF-UNet/releases/tag/v0.1.0)。软件引用信息见[CITATION.cff](CITATION.cff)。

## 许可

代码和项目文档采用[MIT许可](LICENSE)。原始ISLES材料保留提供方的CC BY 4.0条款；软件许可不授予这些材料的使用权。详见[第三方说明](docs/third-party-notices.md)。

## 联系与反馈

如有代码或复现问题，请在 [Issues](https://github.com/M0M0KO/SGMF-UNet/issues) 中附上所用版本和运行命令。
