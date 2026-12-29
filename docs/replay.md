# SGMF-UNet

[English](../README.md) · [中文](../README.zh-CN.md) · [Panel guide](panel-guide.md) · [面板索引](panel-guide.zh-CN.md)

## Offline reproduction

Use Python 3.12 in a separate environment at the repository root. Choose a fresh output directory.

```bash
python -m pip install -r configs/requirements-replay.txt
python -B run.py verify
python -B run.py statistics
python -B run.py figures
```

[run.py](../run.py) prints the output directory. Use `python -B run.py reproduce --out outputs/check` for the combined check and `python -B run.py prepare` to prepare the native layout with current documentation corrections in a separate directory. See the [path guide](layout.md). The [manifest](../MANIFEST.csv) records byte counts and SHA-256 for tracked files except itself. Use the original bytes from the commit ZIP. Verification covers listed files. Each standalone analysis checks its own dependencies.

在仓库根目录使用独立环境。verify 校验清单，statistics 核查统计，figures 绘图，reproduce 合并执行，prepare 还原完整原生目录。输出目录须为新目录。单独复算与绘图不要求说明文件保持原样。

## Evidence

Rebuild the confirmatory tests, 29 secondary hypotheses with Holm adjustment, 18 exploratory effects and 10 component groups. Paired bootstrap with 10,000 draws and seed 2026. Redraw Figure 2 and verify the two Figure 3 ranks without reconstructing images.

复算验证性检验、29 项 Holm 校正、18 项探索性效应和 10 组连通域统计。配对自助抽样 10,000 次，种子 2026。重绘图 2，核验图 3 两个排名，不生成病例图。

## Data reuse

[ISLES](https://doi.org/10.5281/zenodo.7153326) lists CC BY 4.0. Retain attribution and identify transformations. See [notices](third-party-notices.md). No new licence is assigned to case-level scores or masks.

ISLES 标注 CC BY 4.0。保留来源和加工说明，病例得分及掩码不因代码许可而获得新的授权。

## Version history

[v0.1.1](https://github.com/M0M0KO/SGMF-UNet/releases/tag/v0.1.1) · [Downloads](../DOWNLOADS.md)

[Original v0.1.0](https://github.com/M0M0KO/SGMF-UNet/releases/tag/v0.1.0)

The release numbers were consolidated. For earlier downloads, identify the exact commit and SHA-256 in the release notes.

版本号已整理。核对早期下载包时，请按发布说明中的提交号和 SHA-256 区分。
