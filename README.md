# SGMF-UNet

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=flat)](#getting-started)
[![Release](https://img.shields.io/badge/release-v0.1.1-286090?style=flat)](https://github.com/M0M0KO/SGMF-UNet/releases/tag/v0.1.1)
[![Code license](https://img.shields.io/badge/code-MIT-22863a?style=flat)](LICENSE)
[![Data license](https://img.shields.io/badge/data-source%20terms-007973?style=flat)](data/LICENSE.md)
[![Repository size](https://img.shields.io/github/repo-size/M0M0KO/SGMF-UNet?style=flat)](https://github.com/M0M0KO/SGMF-UNet)
[![Stars](https://img.shields.io/github/stars/M0M0KO/SGMF-UNet?style=flat)](https://github.com/M0M0KO/SGMF-UNet/stargazers)
[![Forks](https://img.shields.io/github/forks/M0M0KO/SGMF-UNet?style=flat)](https://github.com/M0M0KO/SGMF-UNet/forks)

[中文](README.zh-CN.md) · [Main findings](#main-findings) · [Getting started](#getting-started) · [Figures and analyses](#figures-and-analyses) · [Reproduction scope](#reproduction-scope) · [Data availability](#data-availability)

**Manuscript** · *SGMF-UNet: spatially guided multimodal feature fusion for ischaemic stroke lesion segmentation*

## Overview

When predicted and reference masks overlap more closely, does the model also detect more small stroke lesions?

On ISLES 2022, SGMF-UNet achieved a higher mean Dice score than SwinUNETR. A separate comparison asked what the three MRI sequences contributed. Combining DWI, ADC and FLAIR improved lesion precision over DWI alone, yet the combined input detected **1,029 small reference components**, compared with **1,040** for DWI alone.

SGMF-UNet combines three sequence-specific pathways in a shared five-scale encoder–decoder. A weight for each sequence at each voxel defines the local context. A spatial map trained with the lesion masks guides channel weighting in the shared features.

The study used 250 annotated ISLES 2022 cases in five-fold cross-validation. In each outer fold, 50 cases were held out for testing. The remaining 200 cases were split into 150 training cases and 50 validation cases to select the training duration. Each model was then refitted on all 200 development cases and evaluated on the held-out test cases. All five outer folds were evaluated for each of the four architectures, using a common 22-epoch training cap. The [reproduction guide](docs/reproduction.md#executed-cross-validation-design) explains how the archived inner-fold settings map to this single internal split per outer fold.

## Main findings

**Reading Figure 2** · Read the overlap and detection results together. Dice measures how closely two masks overlap. The component count asks how many separate lesions the prediction reaches.

![Reading Figure 2](figures/main/Figure_2.png)

**Source data** · [Overlap](data/panels/SGMF_UNet_Full_Modality_Metrics.csv) · [Sequence removal](data/panels/SGMF_UNet_Sequence_Removal_Metrics.csv) · [Lesion components](data/panels/posthoc/component_summary.csv)

| Question | Comparison | Findings and scope |
| --- | --- | --- |
| How well did the masks overlap? | We paired SGMF-UNet and SwinUNETR scores for each held-out case. | Mean out-of-fold Dice was **0.726** (95% CI 0.698 to 0.752). The paired Dice improvement over SwinUNETR was **0.029** (0.020 to 0.039). |
| How precise was lesion detection? | We compared all MRI sequences with DWI alone, averaging precision across patients. | Complete input improved mean lesion precision relative to retained DWI alone by **0.353** (0.318 to 0.388). The symmetric patient-level F1 decomposition describes the numerical contributions of precision and recall, not an imaging mechanism. |
| Did the model find more small lesions? | We pooled counts of detected reference components across patients. | Complete input detected **1,029 of 2,950** reference components smaller than 5 mL, compared with **1,040** for DWI alone. Higher overall overlap and lesion F1 did not translate into more small-component detections. |

[Study details and supplementary results](docs/analysis-guide.md)

## Getting started

### Environment and commands

From the repository root, install the dependencies in a clean Python environment. Check the files and recalculate the public statistics.

```bash
python -m pip install -r configs/requirements-replay.txt
python -B run.py verify
python -B run.py statistics
```

### Expected output

Recompute paired tests and 10,000-draw intervals from 250 cases, including Holm adjustment for 29 secondary hypotheses. Inference on images requires external inputs. The statistics and figure commands print their output directories.

### Redraw the manuscript figures

Figures 1 and 2 show the original artwork. The public command redraws Figure 2. Figure 3 links to the selection diagram. Its case plots require authorised images and masks.

```bash
python -B run.py figures
```

To run all three steps together, use `python -B run.py reproduce`. See the [command guide](docs/native-commands.md) for the original workflows.

## Figures and analyses

| Figure | Analysis | Source data | Code |
| --- | --- | --- | --- |
| [Figure 1](figures/main/Figure_1.png) | Multiscale fusion architecture | [Panel data](docs/panel-guide.md#figure-1) | [Plot script](src/visualization/Fig1_authoring.tex) |
| [Figure 2](figures/main/Figure_2.png) | Dice loss by retained sequences | [Panel data](docs/panel-guide.md#figure-2) | [Plot script](src/visualization/plot_removal.py) |
| [Figure 3](figures/previews/overview.svg) | Case selection and component examples | [Panel data](docs/panel-guide.md#figure-3) | [Plot script](src/visualization/overview.py) · [Case plots](src/visualization/plot_cases.py) |

## Reproduction scope

| Reproduction task | Included materials | Additional requirements |
| --- | --- | --- |
| L1 · Redraw figures | [Panel tables](data/panels) · [Plotting code](src/visualization) | Matplotlib 3.6+ |
| L2 · Check statistics | [250 paired cases and frozen scores](docs/analysis-guide.md) | No segmentation inference |
| L3 · Rerun experiments | [Methods and input requirements](docs/reproduction.md) | Authorized images and masks |

[Detailed methods, results and limitations](docs/analysis-guide.md)

[Statistical replay and input requirements](docs/replay.md)

## Repository structure

| Path | Contents |
| --- | --- |
| [run.py](run.py) | Check, compute, draw or restore the original layout |
| [configs](configs) | Settings, environment and path map |
| [src](src) | Methods, statistics and plotting code |
| [scripts](scripts) | Workflow tools and original entry points |
| [data](data) | Released inputs and reference values |
| [figures](figures) | Available figures or independent previews |
| [examples](examples) | Software examples |
| [tests](tests) | Layout checks and original test suite |
| [docs](docs) | Panel guide, methods and access conditions |

[Path map](configs/paths.csv) · [Running original commands](docs/layout.md)

## Data availability

Obtain original MRI and annotations from [ISLES 2022, Zenodo record 7153326](https://doi.org/10.5281/zenodo.7153326). Raw images, reference masks, fitted checkpoints and manuscript files are not distributed here. Score and split files retain public ISLES identifiers, not hospital identity mappings. Dataset-derived materials retain the applicable source terms and attribution. See [data availability](docs/data-availability.md).

[Cited release · v0.1.0](https://github.com/M0M0KO/SGMF-UNet/releases/tag/v0.1.0) · [Latest release · v0.1.1](https://github.com/M0M0KO/SGMF-UNet/releases/tag/v0.1.1) · [Data sources and terms](data/LICENSE.md) · [All downloads](DOWNLOADS.md)

## Citation

The paper cites [v0.1.0](https://github.com/M0M0KO/SGMF-UNet/releases/tag/v0.1.0). For the maintenance release, cite Ye Nan et al., [v0.1.1](https://github.com/M0M0KO/SGMF-UNet/releases/tag/v0.1.1), using [CITATION.cff](CITATION.cff). If you use a different [tag or commit](docs/replay.md#version-history), cite that revision.

First release · 2026-12-08 UTC

## License

The authors’ code is available under the [MIT License](LICENSE). See the [terms for data and figures](data/LICENSE.md). Third-party materials retain their original terms. See the [ISLES notices](docs/third-party-notices.md).

## Contact

For questions about reproduction, please open an [issue](https://github.com/M0M0KO/SGMF-UNet/issues) with the software version, command, relevant figure or analysis and observed output. Please omit personal data and restricted materials.
