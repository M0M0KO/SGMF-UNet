# SGMF-UNet：多模态MRI卒中病灶分割

论文 **SGMF-UNet: spatially guided multimodal feature fusion for ischaemic stroke lesion segmentation** 的配套代码与派生结果。

[English](README.md) · [复现](docs/reproduction.md) · [方法](docs/methods.md) · [数据](docs/data-availability.md)

## 研究问题

结合DWI、ADC和FLAIR，能否同时改善病灶范围勾画和分散小组件的检出？SGMF-UNet采用三个序列独立分支和一个五尺度共享编码器–解码器。逐体素模态加权形成局部上下文，由病灶标注监督的空间引导图则参与生成作用于共享特征的空间分辨通道门控。

研究使用250例有标注的ISLES 2022病例，进行五折交叉验证。每个外层折留出50例用于测试，其余200例分为150例训练和50例验证，用于选择训练轮数。随后，各模型按选定轮数在全部200例开发病例上重新训练，并在留出的测试病例上评估。四种架构均完成全部五个外层折的评估，训练轮数上限统一为22轮。[复现说明](docs/reproduction.md#executed-cross-validation-design)解释了归档内折设置与每个外层折内单次训练—验证划分的对应关系。

## 主要发现

- 折外平均Dice为 **0.726**（95%置信区间：0.698至0.752）。相对SwinUNETR，配对Dice提高 **0.029**（0.020至0.039）。
- 完整输入相对仅保留DWI，患者平均病灶精确率提高 **0.353**（0.318至0.388）。患者级对称F1分解描述精确率与召回率的数值贡献，不代表影像学机制。
- 完整输入命中了小于5 mL的 **2,950个参考组件中的1,029个**，DWI单独输入命中 **1,040个**。整体重叠和病灶F1提高，并未转化为更多小组件命中。

每位患者为每个模型贡献一次留出预测。跨患者池化的组件计数与患者平均精确率／召回率是不同的汇总方式。

## 快速开始

在仓库根目录使用Python 3.11或3.12：

```bash
python -m pip install -r requirements.txt
python scripts/check_release.py
python scripts/reproduce.py --output-root outputs/reproduction
```

重新计算的统计结果和`verification.json`写入`outputs/reproduction/`。模型与软件检查使用：

```bash
python examples/model_smoke.py
python -m unittest discover -s tests -v
```

模型示例使用随机输入和随机初始化权重，检查输出形状、可用序列掩蔽及 **39,842,462个**可训练参数。历史训练依赖和独立的发布核查环境见[复现说明](docs/reproduction.md)。

## 复现路径

| 路径 | 输入 | 输出 |
| --- | --- | --- |
| 冻结评分 | 保存的患者–模型评分与组件计数 | Bootstrap汇总、原有29项次要检验家族、事后配对效应和F1分解 |
| 模型检查 | 生成张量与论文通道宽度的模型 | 张量形状、可用序列掩蔽和软件测试 |
| 掩膜评分 | 自行提供的同网格二值预测及参考掩膜 | 原始重叠、边界和组件指标 |

评分路径使用固定预测，不训练模型、不重新推理。原始网格上的预测掩膜保留在投稿补充数据中。本仓库未提供原始拟合检查点，也未提供历史预处理／训练的一键流程。更长训练预算的权重不能替代产生这些评分的拟合模型。详见[复现范围](docs/reproduction.md)。

## 仓库目录

| 路径 | 内容 |
| --- | --- |
| `sgmf_unet/` | 模型、损失、评价和统计组件 |
| `scripts/` | 发布检查与冻结结果复核 |
| `configs/` | 归档设置与论文实际执行约定 |
| `source_tables/` | 冻结患者评分、公开病例划分与组件计数 |
| `provenance/` | 来源哈希、20份轮数选择汇总与文件清单 |
| `docs/` | 方法、复现、数据访问和第三方说明 |
| `examples/` | 随机输入模型检查 |
| `tests/` | 软件与执行约定检查 |
| `environment/` | 历史训练依赖与发布核查环境 |

## 数据

原始MRI与标注请从[ISLES 2022 Zenodo记录7153326](https://doi.org/10.5281/zenodo.7153326)获取。本仓库不分发原始影像、参考掩膜、拟合检查点或稿件文件。评分与划分文件保留的是公开ISLES编号，不是医院身份映射。数据派生材料保留适用的来源条款和署名要求。详见[数据可用性](docs/data-availability.md)。

## 引用

Ye Nan, Yulin Li, Xinyu Gao, Kai Wang, Yanping Zhu, Jiatao Yan and Dingyi Lin. *SGMF-UNet: spatially guided multimodal feature fusion for ischaemic stroke lesion segmentation*. 配套论文稿件。

**正式发表信息：** 期刊、年份、文章编号、DOI和出版社链接将在发表后补入本节，并同步至英文README及[CITATION.cff](CITATION.cff)中的优先论文引用。

仓库：<https://github.com/M0M0KO/SGMF-UNet>。引用代码时，请提供实际使用的提交或版本；初始公开版本为[v0.1.0](https://github.com/M0M0KO/SGMF-UNet/releases/tag/v0.1.0)。软件引用信息见[CITATION.cff](CITATION.cff)。

## 许可

代码和项目文档采用[MIT许可](LICENSE)。原始ISLES材料保留提供方的CC BY 4.0条款；软件许可不授予这些材料的使用权。详见[第三方说明](docs/third-party-notices.md)。
