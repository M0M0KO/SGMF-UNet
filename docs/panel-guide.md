# Figures and analyses

[README](../README.md)

Figures 1 and 2 use the original artwork. Figure 3 links to the sampling design only. The clinical images and masks are excluded. In this supplement S1 is a training table. The earlier auxiliary-supervision schematic is indexed separately.


## Figure 1

[Figure 1](../figures/main/Figure_1.png) · [Plot script](../src/visualization/Fig1_authoring.tex)

**Multiscale fusion architecture**

[Editable TikZ source](../src/visualization/Fig1_authoring.tex)

[sgmf_unet.py](../src/sgmf_unet/models/sgmf_unet.py) · [blocks.py](../src/sgmf_unet/models/blocks.py)

| Panel | Measure and selection | Inputs | Plot or check |
| --- | --- | --- | --- |
| 1a | Encoder and decoder, architecture only | — | [sgmf_unet.py](../src/sgmf_unet/models/sgmf_unet.py) |
| 1b | Masked fusion and spatial gate, architecture only | — | [sgmf_unet.py](../src/sgmf_unet/models/sgmf_unet.py) |

## Figure 2

[Figure 2](../figures/main/Figure_2.png) · [Plot script](../src/visualization/plot_removal.py)

**Dice loss by retained sequences**

effects() pairs all 6 reduced inputs with complete input within 250 patients. Seed 2026, 10000 patient draws, 95% intervals.

[SGMF_UNet_Sequence_Removal_Metrics.csv](../data/panels/SGMF_UNet_Sequence_Removal_Metrics.csv) · [SGMF_UNet_Outer_Fold_Assignments.csv](../data/panels/SGMF_UNet_Outer_Fold_Assignments.csv)

[plot_removal.py](../src/visualization/plot_removal.py)

| Panel | Measure and selection | Inputs | Plot or check |
| --- | --- | --- | --- |
| 2 | Complete minus reduced Dice, six paired contrasts | [SGMF_UNet_Sequence_Removal_Metrics.csv](../data/panels/SGMF_UNet_Sequence_Removal_Metrics.csv) · [SGMF_UNet_Outer_Fold_Assignments.csv](../data/panels/SGMF_UNet_Outer_Fold_Assignments.csv) | [effects()](../src/visualization/plot_removal.py#L17) |

## Figure 3

[Figure 3](../figures/previews/overview.svg) · [Plot script](../src/visualization/overview.py)

Case selection only.

[Full input](../data/panels/SGMF_UNet_Full_Modality_Metrics.csv)

| Panel | Measure and selection | Inputs | Plot or check |
| --- | --- | --- | --- |
| 3a | Zero-based rank 125, full-input Dice only | [SGMF_UNet_Full_Modality_Metrics.csv](../data/panels/SGMF_UNet_Full_Modality_Metrics.csv) | [check()](../scripts/check_case_selection.py#L6) |
| 3b | Zero-based rank 25, full-input Dice only | [SGMF_UNet_Full_Modality_Metrics.csv](../data/panels/SGMF_UNet_Full_Modality_Metrics.csv) | [check()](../scripts/check_case_selection.py#L6) |
| 3c | Detected component below 0.5 mL, masks required | External masks and evidence | [Case plots](../src/visualization/plot_cases.py) |
| 3d | Missed component below 5 mL, masks required | External masks and evidence | [Case plots](../src/visualization/plot_cases.py) |

## Earlier schematic S1

**Fusion and auxiliary supervision**

See implementation for supervision paths. Artwork unavailable.

[blocks.py](../src/sgmf_unet/models/blocks.py) · [losses.py](../src/sgmf_unet/losses.py)

| Panel | Measure and selection | Inputs | Plot or check |
| --- | --- | --- | --- |
| S1 | Auxiliary supervision, implementation only | — | [losses.py](../src/sgmf_unet/losses.py) |


## Figure 3 with authorised inputs

The [case plotter](../src/visualization/plot_cases.py) follows the Figure 3 layout, omitting case identifiers. Use a private directory for all inputs and outputs. Install NumPy, nibabel and Matplotlib.

```bash
python -B src/visualization/plot_cases.py --cases CASES --evidence EVIDENCE.json --provenance PROVENANCE.json --output PRIVATE.png
```

Use the two original ranked cases. Each CASES/SUBJECT folder needs dwi.nii.gz, label.nii.gz and a MODEL_prediction.nii.gz mask for each model below. Supply the archived component_examples_available array in EVIDENCE.json and the cases array in PROVENANCE.json. Check that the largest eligible detected component under 0.5 mL and largest all-missed component belong to the near-median and low-Dice cases respectively.

```text
MODEL = sgmf_unet, monai_unet, segresnet, swinunetr
component_examples_available[] = subject, component, slice, volume_ml, sgmf_detected, all_missed, max_iou[MODEL]
cases[] = subject_id, models[MODEL].archived_dice_3d
```
