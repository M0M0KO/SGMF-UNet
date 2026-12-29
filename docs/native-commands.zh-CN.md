# 原工程命令

[README](../README.zh-CN.md)

先在仓库根目录运行 `python -B run.py prepare --out ../native`，然后进入 `../native`。下文旧命令中的根目录均指还原目录。需要外部输入或训练的命令不属于默认复算。

### 环境与命令

请使用 Python 3.11 或 3.12，在仓库根目录运行以下命令。

```bash
python -m pip install -r requirements.txt
python scripts/check_release.py
python scripts/reproduce.py --output-root outputs/reproduction
```

### 预期输出

重新计算的统计结果和 `verification.json` 写入 `outputs/reproduction/`。以下命令单独检查模型和软件实现。

```bash
python examples/model_smoke.py
python -m unittest discover -s tests -v
```

模型示例使用随机输入和随机初始化权重，检查输出形状、可用序列掩蔽及 **39,842,462** 个可训练参数。历史训练依赖和独立的发布核查环境见[复现说明](../docs/reproduction.md)。

[发布检查](https://github.com/M0M0KO/SGMF-UNet/actions/workflows/checks.yml) · [核验依赖](../configs/environment/verification-requirements.txt)

### 重绘论文图表

定量预览为独立重绘，架构实现另列。使用 python run.py verify 核验评分组合、外折分配及患者对应，不启动拟合。

```bash
python run.py reproduce
```

