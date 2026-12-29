# Study details and supplementary results

[README](../README.md) · [Panel data](panel-guide.md) · [Commands](native-commands.md)

Figures 1 and 2 show the original artwork. The public command redraws Figure 2. Figure 3 links to the selection diagram. Its case plots require authorised images and masks.

Each patient contributes one held-out prediction per model. Pooled component counts and patient-averaged precision/recall are different summaries.

## Analysis details

The scripts recalculate statistics from saved scores. The manuscript artwork is separate.

| Figure or analysis | Comparison | Code and sources |
| --- | --- | --- |
| Overlap | Compare paired Dice scores | [reproduce.py](../scripts/reproduce.py) · [SGMF_UNet_Full_Modality_Metrics.csv](../data/panels/SGMF_UNet_Full_Modality_Metrics.csv) |
| Sequence removal | Score different input sequences | [reproduce.py](../scripts/reproduce.py) · [SGMF_UNet_Sequence_Removal_Metrics.csv](../data/panels/SGMF_UNet_Sequence_Removal_Metrics.csv) |
| Lesion detection | Count lesions by component size | [component_patient_counts.csv](../data/panels/posthoc/component_patient_counts.csv) · [component_summary.csv](../data/panels/posthoc/component_summary.csv) |
| Case splits | Check for overlap between training and test cases | [check_release.py](../scripts/check_release.py) · [SGMF_UNet_Training_Partitions.csv](../data/panels/SGMF_UNet_Training_Partitions.csv) |

Figures 1 and 2 use the original artwork. Figure 3 links to the sampling design only. The clinical images and masks are excluded. In this supplement S1 is a training table. The earlier auxiliary-supervision schematic is indexed separately.

## Evidence and limits

| Analysis | Inputs | Outputs |
| --- | --- | --- |
| Frozen scores | Saved patient-model scores and component counts | Bootstrap summaries, the original 29-test secondary family, post hoc paired effects and F1 decomposition |
| Model checks | Generated tensors and the published-width model | Tensor shapes, availability masking and software tests |
| Mask scoring | User-supplied same-grid binary predictions and reference masks | Original overlap, boundary and component metrics |

The score route uses fixed predictions without training or inference. Rescoring requires authorised prediction and reference masks on the same native grid. Keep these files in controlled storage. Original fitted checkpoints and a one-command historical preprocessing/training pipeline are not included. Longer-budget weights are not substitutes for the fitted models that produced these scores. See [reproduction coverage](../docs/reproduction.md).

[Methods](../docs/methods.md) · [Reproduction guide](../docs/reproduction.md) · [Data sources](../docs/data-availability.md) · [Downloads](../DOWNLOADS.md)

## Sources, citation and terms

The [file inventory](https://github.com/M0M0KO/SGMF-UNet/blob/v0.1.0/provenance/release_manifest.json) records the [original tagged snapshot](https://github.com/M0M0KO/SGMF-UNet/tree/v0.1.0).

Ye Nan, Yulin Li, Xinyu Gao, Kai Wang, Yanping Zhu, Jiatao Yan and Dingyi Lin. *SGMF-UNet: spatially guided multimodal feature fusion for ischaemic stroke lesion segmentation*.

Specify the software version you used. Include the article DOI when available.

[Terms for derived data and third-party materials](../data/LICENSE.md)

Code and project documentation are released under the [MIT License](../LICENSE). Original ISLES materials retain their provider's CC BY 4.0 terms. The software licence does not grant rights to those materials. See [third-party notices](../docs/third-party-notices.md).
