# SGMF-UNet｜多模态 MRI 卒中病灶分割

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=flat)](#快速上手)
[![Release](https://img.shields.io/badge/release-v0.1.1-286090?style=flat)](https://github.com/M0M0KO/SGMF-UNet/releases/tag/v0.1.1)
[![Code license](https://img.shields.io/badge/code-MIT-22863a?style=flat)](LICENSE)
[![Data license](https://img.shields.io/badge/data-source%20terms-007973?style=flat)](data/LICENSE.md)
[![Repository size](https://img.shields.io/github/repo-size/M0M0KO/SGMF-UNet?style=flat)](https://github.com/M0M0KO/SGMF-UNet)
[![Stars](https://img.shields.io/github/stars/M0M0KO/SGMF-UNet?style=flat)](https://github.com/M0M0KO/SGMF-UNet/stargazers)
[![Forks](https://img.shields.io/github/forks/M0M0KO/SGMF-UNet?style=flat)](https://github.com/M0M0KO/SGMF-UNet/forks)

[English](README.md) · [主要发现](#主要发现) · [快速上手](#快速上手) · [图表与分析](#图表与分析) · [复现范围](#复现范围) · [数据获取](#数据获取)

**论文** · *SGMF-UNet: spatially guided multimodal feature fusion for ischaemic stroke lesion segmentation*

## 研究概述

预测掩膜与参考掩膜的重叠程度更高，是否意味着模型也能检出更多小卒中病灶？

在 ISLES 2022 数据上，SGMF-UNet 的平均 Dice 高于 SwinUNETR。我们还比较了不同 MRI 序列的贡献。与仅保留 DWI 相比，联合使用 DWI、ADC 和 FLAIR 提高了病灶精确率，但命中的小病灶组件数从 **1,040** 降至 **1,029**。

SGMF-UNet 用三个分支处理各 MRI 序列，并共享一个五尺度编码器–解码器。模型在每个体素上为各序列分配权重，形成局部信息。病灶标注监督下学到的空间引导图进一步调节共享特征中各位置的通道权重。

研究使用 250 例有标注的 ISLES 2022 病例，进行五折交叉验证。每个外层折留出 50 例用于测试，其余 200 例分为 150 例训练和 50 例验证，用于选择训练轮数。随后，各模型按选定轮数在全部 200 例开发病例上重新训练，并在留出的测试病例上评估。四种架构均完成全部五个外层折的评估，训练轮数上限统一为 22 轮。[复现说明](docs/reproduction.md#executed-cross-validation-design)解释了归档内折设置与每个外层折内单次训练—验证划分的对应关系。

## 主要发现

**怎样读图 2** · 先看预测掩膜与参考掩膜的重叠程度，再看预测命中了多少个独立的病灶组件。两项指标回答不同的问题。

![怎样读图 2](figures/main/Figure_2.png)

**源数据** · [掩膜重叠](data/panels/SGMF_UNet_Full_Modality_Metrics.csv) · [移除序列](data/panels/SGMF_UNet_Sequence_Removal_Metrics.csv) · [病灶组件](data/panels/posthoc/component_summary.csv)

| 研究问题 | 比较方法 | 主要发现与适用范围 |
| --- | --- | --- |
| 预测掩膜与参考掩膜有多接近？ | 对每例留出病例，配对比较 SGMF-UNet 与 SwinUNETR 的评分。 | 折外平均 Dice 为 **0.726**（95% 置信区间：0.698 至 0.752）。相对 SwinUNETR，配对 Dice 提高 **0.029**（0.020 至 0.039）。 |
| 病灶检出的精确率有多高？ | 比较完整输入与仅保留 DWI 时的病灶精确率，再按患者取平均。 | 完整输入相对仅保留 DWI，患者平均病灶精确率提高 **0.353**（0.318 至 0.388）。患者级对称 F1 分解描述精确率与召回率的数值贡献，不代表影像学机制。 |
| 是否检出了更多小病灶？ | 汇总所有患者被命中的参考组件数。 | 完整输入命中了小于 5 mL 的 **2,950 个参考组件中的 1,029 个**，DWI 单独输入命中 **1,040 个**。整体重叠和病灶 F1 提高，并未转化为更多小组件命中。 |

[研究详情与补充结果](docs/analysis-guide.zh-CN.md)

## 快速上手

### 环境与命令

在仓库根目录使用独立的 Python 环境安装依赖，校验文件并复算公开统计结果。

```bash
python -m pip install -r configs/requirements-replay.txt
python -B run.py verify
python -B run.py statistics
```

### 预期输出

从 250 例评分复算配对检验、1 万次重采样区间和 29 项次要假设的 Holm 校正。影像推断需要外部输入。统计和绘图命令会显示输出目录。

### 重绘论文图表

图 1、2 展示 论文原图。公开命令重绘图 2。图 3 链接到选例示意图，重绘病例图需要获准使用的影像和掩膜。

```bash
python -B run.py figures
```

运行 `python -B run.py reproduce` 可依次完成以上三步。原始工作流程见[命令指南](docs/native-commands.zh-CN.md)。

## 图表与分析

| 图号 | 分析 | 源数据 | 代码 |
| --- | --- | --- | --- |
| [图 1](figures/main/Figure_1.png) | 多尺度融合架构 | [面板数据](docs/panel-guide.zh-CN.md#figure-1) | [绘图脚本](src/visualization/Fig1_authoring.tex) |
| [图 2](figures/main/Figure_2.png) | 保留序列与 Dice 降幅 | [面板数据](docs/panel-guide.zh-CN.md#figure-2) | [绘图脚本](src/visualization/plot_removal.py) |
| [图 3](figures/previews/overview.svg) | 病例选择与连通域示例 | [面板数据](docs/panel-guide.zh-CN.md#figure-3) | [绘图脚本](src/visualization/overview.py) · [病例绘图](src/visualization/plot_cases.py) |

## 复现范围

| 复现任务 | 已提供材料 | 额外条件 |
| --- | --- | --- |
| L1 · 重绘图表 | [面板表](data/panels) · [绘图代码](src/visualization) | Matplotlib 3.6+ |
| L2 · 核对统计 | [250 例配对与冻结评分](docs/analysis-guide.zh-CN.md) | 不含掩膜推理 |
| L3 · 重跑实验 | [方法与输入要求](docs/reproduction.md) | 获准影像与掩膜 |

[详细方法、结果与局限](docs/analysis-guide.zh-CN.md)

[统计复算与输入要求](docs/replay.md)

## 仓库结构

| 路径 | 内容 |
| --- | --- |
| [run.py](run.py) | 校验、复算、绘图和还原原目录 |
| [configs](configs) | 配置、环境和路径对照 |
| [src](src) | 研究方法、统计与绘图实现 |
| [scripts](scripts) | 辅助工具与原生入口 |
| [data](data) | 已有公开输入与参考值 |
| [figures](figures) | 已提供的图件或独立重绘预览 |
| [examples](examples) | 运行示例 |
| [tests](tests) | 目录校验和原始测试 |
| [docs](docs) | 面板索引、方法与获取条件 |

[路径对照](configs/paths.csv) · [原命令运行说明](docs/layout.md)

## 数据获取

原始 MRI 与标注请从[ISLES 2022 Zenodo 记录 7153326](https://doi.org/10.5281/zenodo.7153326)获取。本仓库不分发原始影像、参考掩膜、拟合检查点或稿件文件。评分与划分文件保留的是公开 ISLES 编号，不是医院身份映射。数据派生材料保留适用的来源条款和署名要求。详见[数据可用性](docs/data-availability.md)。

[论文引用版 · v0.1.0](https://github.com/M0M0KO/SGMF-UNet/releases/tag/v0.1.0) · [最新发布版 · v0.1.1](https://github.com/M0M0KO/SGMF-UNet/releases/tag/v0.1.1) · [数据来源与条款](data/LICENSE.md) · [全部下载](DOWNLOADS.md)

## 引用

论文引用 [v0.1.0](https://github.com/M0M0KO/SGMF-UNet/releases/tag/v0.1.0)。使用维护版时，请按 [CITATION.cff](CITATION.cff) 注明作者（Ye Nan 等）和版本 [v0.1.1](https://github.com/M0M0KO/SGMF-UNet/releases/tag/v0.1.1)。如使用其他版本，请注明实际使用的[标签或提交号](docs/replay.md#version-history)。

首次发布 · 2026-12-08 UTC

## 许可

作者代码采用 [MIT 许可证](LICENSE)。数据和图表详见[使用条款](data/LICENSE.md)。第三方材料保留原许可。详见 [ISLES 第三方说明](docs/third-party-notices.md)。

## 联系与反馈

如有复现问题，请在 [Issue](https://github.com/M0M0KO/SGMF-UNet/issues) 中注明软件版本、运行命令、相关图号或分析及实际输出。请勿附上个人数据或受限材料。
