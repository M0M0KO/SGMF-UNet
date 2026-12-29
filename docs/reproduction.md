# Reproduction guide

[Original commands run in the prepared directory · 原工程命令在还原目录执行](layout.md)

[English](../README.md) · [中文](../README.zh-CN.md) · [Methods](methods.md) · [Figures and analyses](../README.md#figures-and-analyses) · **Reproduction guide** · [Data sources](data-availability.md) · [Downloads](../DOWNLOADS.md)

Run the commands below at the repository root. They check the case splits and recompute statistics from [saved scores](../data). The manuscript artwork is separate.

## 1. Payload and split checks

```bash
python scripts/check_release.py
```

Checks the presence of listed files, 250 public case identifiers, five non-overlapping outer test sets, each 150/50 executed inner split and 20 epoch-selection summaries. The release inventory is in [provenance/release_manifest.json](../configs/provenance/release_manifest.json).

### Executed cross-validation design

The experiment used five-fold cross-validation with a single internal training-validation split per outer fold. All five outer folds were evaluated for each of the four models. Each outer fold held out 50 test cases; the other 200 cases supplied 150 training cases and 50 validation cases for training-duration selection. Each model was then refitted on all 200 development cases for the selected duration before evaluation on that fold's 50 test cases. The held-out test cases were excluded from training and duration selection.

Four candidate inner splits were generated within each 200-case development set with seed `43 + outer_fold`. Only split 0 was used for duration selection in each outer fold; inner indices 1-3 were not run. Thus, the 20 recorded duration-selection runs are four models across five outer folds, not four inner folds within each outer fold. This was not a complete five-outer-by-four-inner nested cross-validation experiment.

[configs/archived](../configs/archived) preserves the historical YAML files unchanged. Their `inner_folds: 4` records the number of generated inner splits, whereas [configs/paper_execution.json](../configs/paper_execution.json) records `outer_folds: 5` and `executed_inner_folds: [0]`. The `[0]` refers to the internal split used separately within every outer fold, not to a single evaluated outer fold. The exact case assignments and 20 epoch-selection summaries are retained in [source_tables/SGMF_UNet_Training_Partitions.csv](../data/panels/SGMF_UNet_Training_Partitions.csv) and [provenance/epoch_selection.json](../configs/provenance/epoch_selection.json). The internal general-purpose orchestration script that iterated all candidate inner folds is not included as a reproduction entry point.

## 2. Frozen-result reproduction

```bash
python scripts/reproduce.py --output-root outputs/reproduction
```

| Input | Recomputed output |
| --- | --- |
| [full_records.json](../data/reference/full_records.json) | Four-model descriptive bootstrap, primary paired Dice, 29 secondary paired comparisons and Holm signed-rank tests, patient-clustered small-component recall |
| [SGMF_UNet_Sequence_Removal_Metrics.csv](../data/panels/SGMF_UNet_Sequence_Removal_Metrics.csv) | Six reduced-subset post hoc lesion precision/recall/F1 paired effects and the full-versus-DWI symmetric F1 decomposition |
| [posthoc/component_patient_counts.csv](../data/panels/posthoc/component_patient_counts.csv) | Ten pooled component-count summaries |

The existing statistics implementation is used unchanged. Input ordering and metric-loop order are retained because successive bootstrap draws depend on them. The decomposition uses one common patient-resampling matrix for its terms. Expected numeric values are compared with absolute tolerance 1e-12 and relative tolerance 1e-10, accommodating floating-point differences without accepting changes at reported precision.

Compare the generated files against the [reference outputs](../data/reference/expected). The script writes [confirmatory_statistics.json](../data/reference/expected/confirmatory_statistics.json), [posthoc_paired_effects.json](../data/reference/expected/posthoc_paired_effects.json), `component_summary.json`, [f1_decomposition.json](../data/reference/expected/f1_decomposition.json) and `verification.json`. It does not overwrite frozen inputs or rerun predictions. It does not regenerate every manuscript table layout, figures, lesion-burden stratification or conditional surface-distance analysis.

## 3. Model and loss checks

```bash
python examples/model_smoke.py
python -m unittest discover -s tests -v
```

The full-width example verifies 39,842,462 trainable parameters and a 32-cubed random-input forward pass. Tests check availability masking, tensor dimensions, loss differentiation and evaluation conventions. Examples use one CPU thread for portable software checks; these are not patient-level validation or GPU training qualification.

## Environments

[environment/recorded-requirements.txt](../configs/environment/recorded-requirements.txt) preserves the supplementary code's recorded package pins. The retained training records report Python 3.11.15, PyTorch 2.13.0+cu130, MONAI 1.6.0 and CUDA build 13.0. These historical records are not a claim that the public-release checks ran in that environment.

The complete local release checks use Python 3.12.4, NumPy 2.5.2, SciPy 1.18.1, PyTorch 2.7.1+cpu and MONAI 1.5.2. [environment/verification-requirements.txt](../configs/environment/verification-requirements.txt) records this separate environment. Frozen-score reproduction was also checked with NumPy 1.26.4 and SciPy 1.17.0. The model checks run on CPU. Reproducing saved-score statistics does not establish numerically identical GPU training in a different environment.

## Re-training and missing weights

No training or inference was launched to prepare this release. The original fitted checkpoints are not provided. A new training run would be a new fit, even if it used the same split and epoch cap. Full historical raw-image preparation, training orchestration and checkpoint recovery are outside this release's executable coverage. Use the exact split tables and [paper_execution.json](../configs/paper_execution.json) when implementing an independent training pipeline; do not train all four planned inner folds and describe it as the original experiment.

## File checks

The public checks use the inventory to locate required files. Archived digests describe the original snapshot. They are not compared with the working copy.
