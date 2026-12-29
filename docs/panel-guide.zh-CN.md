# 图表与分析

[README](../README.zh-CN.md)

图 1 和图 2 使用论文原图。图 3 仅展示选例方案，临床影像和掩膜未收录。本版补充材料 S1 是训练记录表，旧版辅助监督示意图单列。


<a id="figure-1"></a>

## 图 1

[图 1](../figures/main/Figure_1.png) · [绘图脚本](../src/visualization/Fig1_authoring.tex)

**多尺度融合架构**

[可编辑 TikZ 图源](../src/visualization/Fig1_authoring.tex)

[sgmf_unet.py](../src/sgmf_unet/models/sgmf_unet.py) · [blocks.py](../src/sgmf_unet/models/blocks.py)

| 面板 | 指标与筛选 | 输入 | 绘图或核验入口 |
| --- | --- | --- | --- |
| 1a | 编码器和解码器，仅实现 · Encoder and decoder, architecture only | — | [sgmf_unet.py](../src/sgmf_unet/models/sgmf_unet.py) |
| 1b | 掩码融合和门控，仅实现 · Masked fusion and spatial gate, architecture only | — | [sgmf_unet.py](../src/sgmf_unet/models/sgmf_unet.py) |

<a id="figure-2"></a>

## 图 2

[图 2](../figures/main/Figure_2.png) · [绘图脚本](../src/visualization/plot_removal.py)

**保留序列与 Dice 降幅**

effects() 在 250 名患者内将 6 种缩减输入与完整输入配对。种子 2026，10000 次患者重采样，95% 区间。

[SGMF_UNet_Sequence_Removal_Metrics.csv](../data/panels/SGMF_UNet_Sequence_Removal_Metrics.csv) · [SGMF_UNet_Outer_Fold_Assignments.csv](../data/panels/SGMF_UNet_Outer_Fold_Assignments.csv)

[plot_removal.py](../src/visualization/plot_removal.py)

| 面板 | 指标与筛选 | 输入 | 绘图或核验入口 |
| --- | --- | --- | --- |
| 2 | 完整减删减输入，六组配对 · Complete minus reduced Dice, six paired contrasts | [SGMF_UNet_Sequence_Removal_Metrics.csv](../data/panels/SGMF_UNet_Sequence_Removal_Metrics.csv) · [SGMF_UNet_Outer_Fold_Assignments.csv](../data/panels/SGMF_UNet_Outer_Fold_Assignments.csv) | [effects()](../src/visualization/plot_removal.py#L17) |

<a id="figure-3"></a>

## 图 3

[图 3](../figures/previews/overview.svg) · [绘图脚本](../src/visualization/overview.py)

仅复核选例。

[Full input](../data/panels/SGMF_UNet_Full_Modality_Metrics.csv)

| 面板 | 指标与筛选 | 输入 | 绘图或核验入口 |
| --- | --- | --- | --- |
| 3a | 完整输入排名 125，仅选例 · Zero-based rank 125, full-input Dice only | [SGMF_UNet_Full_Modality_Metrics.csv](../data/panels/SGMF_UNet_Full_Modality_Metrics.csv) | [check()](../scripts/check_case_selection.py#L6) |
| 3b | 完整输入排名 25，仅选例 · Zero-based rank 25, full-input Dice only | [SGMF_UNet_Full_Modality_Metrics.csv](../data/panels/SGMF_UNet_Full_Modality_Metrics.csv) | [check()](../scripts/check_case_selection.py#L6) |
| 3c | 需掩码，检出病灶 · Detected component below 0.5 mL, masks required | 库外掩膜与测量结果 | [病例绘图](../src/visualization/plot_cases.py) |
| 3d | 需掩码，漏检病灶 · Missed component below 5 mL, masks required | 库外掩膜与测量结果 | [病例绘图](../src/visualization/plot_cases.py) |

<a id="figure-s1"></a>

## 旧版示意图 S1

**融合与辅助监督**

监督路径见实现，未提供原图。

[blocks.py](../src/sgmf_unet/models/blocks.py) · [losses.py](../src/sgmf_unet/losses.py)

| 面板 | 指标与筛选 | 输入 | 绘图或核验入口 |
| --- | --- | --- | --- |
| S1 | 辅助监督，仅实现 · Auxiliary supervision, implementation only | — | [losses.py](../src/sgmf_unet/losses.py) |


## 用获准输入重绘图 3

[病例绘图脚本](../src/visualization/plot_cases.py)沿用图 3 的布局，去除病例编号。所有输入和输出均保存在私有目录。需安装 NumPy、nibabel 和 Matplotlib。

```bash
python -B src/visualization/plot_cases.py --cases CASES --evidence EVIDENCE.json --provenance PROVENANCE.json --output PRIVATE.png
```

使用原排名选出的两例。每个 CASES/SUBJECT 目录含 dwi.nii.gz、label.nii.gz 和下列四个模型各自的 MODEL_prediction.nii.gz。EVIDENCE.json 提供原始 component_examples_available 数组，PROVENANCE.json 提供 cases 数组。核对小于 0.5 mL 的最大合格检出病灶和全部模型漏检的最大候选病灶分别对应中位附近和低 Dice 病例。

```text
MODEL = sgmf_unet, monai_unet, segresnet, swinunetr
component_examples_available[] = subject, component, slice, volume_ml, sgmf_detected, all_missed, max_iou[MODEL]
cases[] = subject_id, models[MODEL].archived_dice_3d
```
