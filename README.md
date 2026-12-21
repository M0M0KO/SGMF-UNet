# SGMF-UNet: multimodal MRI stroke lesion segmentation

[![Release checks](https://img.shields.io/github/actions/workflow/status/M0M0KO/SGMF-UNet/checks.yml?style=flat)](https://github.com/M0M0KO/SGMF-UNet/actions/workflows/checks.yml)
[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB?style=flat)](#getting-started)
[![Release](https://img.shields.io/github/v/release/M0M0KO/SGMF-UNet?style=flat)](https://github.com/M0M0KO/SGMF-UNet/releases)
[![License](https://img.shields.io/badge/license-MIT-22863a?style=flat)](LICENSE)
[![Repository size](https://img.shields.io/github/repo-size/M0M0KO/SGMF-UNet?style=flat)](https://github.com/M0M0KO/SGMF-UNet)
[![Stars](https://img.shields.io/github/stars/M0M0KO/SGMF-UNet?style=flat)](https://github.com/M0M0KO/SGMF-UNet/stargazers)
[![Forks](https://img.shields.io/github/forks/M0M0KO/SGMF-UNet?style=flat)](https://github.com/M0M0KO/SGMF-UNet/forks)

[中文](README.zh-CN.md) · [Reproduction](docs/reproduction.md) · [Methods](docs/methods.md) · [Data](docs/data-availability.md)

This repository contains code and supporting materials for the following manuscript.

**SGMF-UNet: spatially guided multimodal feature fusion for ischaemic stroke lesion segmentation**

[Ye Nan, Yulin Li, Xinyu Gao, Kai Wang, Yanping Zhu, Jiatao Yan, Dingyi Lin](CITATION.cff)

## Overview

We evaluated how combining DWI, ADC and FLAIR affects stroke lesion segmentation. On ISLES 2022, SGMF-UNet improved mean Dice over SwinUNETR. We also assessed detection of separate lesion components.

SGMF-UNet uses three sequence-specific pathways and a shared five-scale encoder-decoder. Voxelwise modality weighting forms local context, while lesion-supervised spatial guidance conditions a spatially resolved channel gate on shared features.

The study used 250 annotated ISLES 2022 cases in five-fold cross-validation. In each outer fold, 50 cases were held out for testing. The remaining 200 cases were split into 150 training cases and 50 validation cases to select the training duration. Each model was then refitted on all 200 development cases and evaluated on the held-out test cases. All five outer folds were evaluated for each of the four architectures, using a common 22-epoch training cap. The [reproduction guide](docs/reproduction.md#executed-cross-validation-design) explains how the archived inner-fold settings map to this single internal split per outer fold.

## Main findings

- Mean out-of-fold Dice was **0.726** (95% CI 0.698 to 0.752). The paired Dice improvement over SwinUNETR was **0.029** (0.020 to 0.039).
- Complete input improved mean lesion precision relative to retained DWI alone by **0.353** (0.318 to 0.388). The symmetric patient-level F1 decomposition describes the numerical contributions of precision and recall, not an imaging mechanism.
- Complete input detected **1,029 of 2,950** reference components smaller than 5 mL, compared with **1,040** for DWI alone. Higher overall overlap and lesion F1 did not translate into more small-component detections.

Each patient contributes one held-out prediction per model. Pooled component counts and patient-averaged precision/recall are different summaries.

## Getting started

### Environment and commands

Run from the repository root with Python 3.11 or 3.12:

```bash
python -m pip install -r requirements.txt
python scripts/check_release.py
python scripts/reproduce.py --output-root outputs/reproduction
```

### Expected outputs

Recomputed statistics and `verification.json` are written to `outputs/reproduction/`. For model and software checks:

```bash
python examples/model_smoke.py
python -m unittest discover -s tests -v
```

The model example uses random inputs and randomly initialised weights, checking output shapes, availability masking and **39,842,462** trainable parameters. Recorded training dependencies and the separate release-check environment are described in the [reproduction guide](docs/reproduction.md).

## Figures and analyses

[Analysis guide](docs/reproduction.md) · The workflow recomputes statistics without redrawing the manuscript figures.

| Figure or analysis | Figure, code or method | Source |
| --- | --- | --- |
| Dice | [reproduce.py](scripts/reproduce.py) | [source_tables](source_tables/) |
| ISLES | [check_release.py](scripts/check_release.py) | [SGMF_UNet_Training_Partitions.csv](source_tables/SGMF_UNet_Training_Partitions.csv) |

## Reproduction scope

| Route | Inputs | Outputs |
| --- | --- | --- |
| Frozen scores | Saved patient-model scores and component counts | Bootstrap summaries, the original 29-test secondary family, post hoc paired effects and F1 decomposition |
| Model checks | Generated tensors and the published-width model | Tensor shapes, availability masking and software tests |
| Mask scoring | User-supplied same-grid binary predictions and reference masks | Original overlap, boundary and component metrics |

The score route uses fixed predictions without training or inference. Native prediction masks remain in the submission's supplementary data. Original fitted checkpoints and a one-command historical preprocessing/training pipeline are not included. Longer-budget weights are not substitutes for the fitted models that produced these scores. See [reproduction coverage](docs/reproduction.md).

## Repository structure

| Path | Contents |
| --- | --- |
| `sgmf_unet/` | Model, loss, evaluation and statistical components |
| `scripts/` | Release checks and frozen-result reproduction |
| `configs/` | Archived settings and actual paper-execution contract |
| `source_tables/` | Frozen patient scores, public-case splits and component counts |
| `provenance/` | Source records, 20 epoch-selection summaries and payload manifest |
| `docs/` | Methods, reproduction, data access and third-party notices |
| `examples/` | Random-input model check |
| `tests/` | Software and execution-contract checks |
| `environment/` | Recorded training dependencies and release-check environment |

## Data availability

Obtain original MRI and annotations from [ISLES 2022, Zenodo record 7153326](https://doi.org/10.5281/zenodo.7153326). Raw images, reference masks, fitted checkpoints and manuscript files are not distributed here. Score and split files retain public ISLES identifiers, not hospital identity mappings. Dataset-derived materials retain the applicable source terms and attribution. See [data availability](docs/data-availability.md).

## Citation

Ye Nan, Yulin Li, Xinyu Gao, Kai Wang, Yanping Zhu, Jiatao Yan and Dingyi Lin. *SGMF-UNet: spatially guided multimodal feature fusion for ischaemic stroke lesion segmentation*. Associated manuscript.

**Publication details:** Journal, year, article number, DOI and publisher link will be added here after publication and synchronised with the Chinese README and the preferred paper citation in [CITATION.cff](CITATION.cff).

Repository: <https://github.com/M0M0KO/SGMF-UNet>. When citing code, include the commit or release used; the initial public release is [v0.1.0](https://github.com/M0M0KO/SGMF-UNet/releases/tag/v0.1.0). Software metadata: [CITATION.cff](CITATION.cff).

## License

Code and project documentation are released under the [MIT License](LICENSE). Original ISLES materials retain their provider's CC BY 4.0 terms; the software licence does not grant rights to those materials. See [third-party notices](docs/third-party-notices.md).

## Contact

For questions about the code or results, [open an issue](https://github.com/M0M0KO/SGMF-UNet/issues). Include the version and the command you ran.
