# Methods

[English](../README.md) · [中文](../README.zh-CN.md) · **Methods** · [Figures and analyses](../README.md#figures-and-analyses) · [Reproduction guide](reproduction.md) · [Data sources](data-availability.md) · [Downloads](../DOWNLOADS.md)

The [case assignments](../data/panels/SGMF_UNet_Training_Partitions.csv) and [execution settings](../configs/paper_execution.json) document the validation design.

## Network

The shared encoder widths are 32, 64, 128, 256 and 384. Each independent modality pathway has widths 12, 24, 48, 80 and 80. The first scale preserves spatial resolution; scales 2-5 downsample by two. Four decoder stages recover full-resolution two-class logits. Auxiliary logits and guidance supervision are training outputs.

At each scale, projected modality features are scored jointly with the shared feature. Availability-masked softmax normalises across available sequences. Both input channels and projected features of absent sequences are zeroed. The weighted context and shared feature produce a supervised spatial guidance map, followed by a channel-and-location-resolved gate. Gated shared features are concatenated with context before fusion.

The model, block, loss, evaluation and statistics files are copied without changing their bytes from the manuscript's supplementary code. Archived module switches are implementation options, not evidence that module ablations were completed.

## Partitions and optimisation

- Dataset: all 250 annotated public ISLES 2022 training cases, internal patient-based evaluation.
- Outer split: five folds; 200 development and 50 held-out cases per fold, seed 42.
- Internal training/validation: one 150/50 split per outer fold for training-duration selection; 150 batches per epoch, batch size one, validation each epoch.
- Duration: at most 22 epochs, patience eight, earliest maximum validation Dice selected. All 20 duration-selection runs (four models across five outer folds) reached the cap without early stopping.
- Refit: all 200 development cases for the selected fixed duration; 200 batches per epoch, no separate validation set.
- SGMF refit durations, outer folds 0-4: 19, 22, 20, 22 and 22 epochs.

The executed design was five-fold cross-validation with a single internal training-validation split per outer fold. [Reproduction details](reproduction.md#executed-cross-validation-design) document the pre-generated inner splits and their archived indices.

## Endpoints

Patient-level Dice measures whole-mask overlap. Surface metrics use millimetres, with NSD tolerance 1 mm and the original field-of-view-diagonal penalty for unilateral-empty masks. Lesion precision/recall/F1 use six-connected components and maximum-cardinality one-to-one matching at IoU >= 0.10.

Small-component recall counts reference components with volume strictly below 5 mL. Each reference component is evaluated independently against predictions at IoU >= 0.10; one predicted component can match multiple reference components. Component counts pooled across patients differ from averages of patient-level precision and recall.

## Statistics and input subsets

The original patient bootstrap uses 10,000 percentile resamples and seed 2026, conditional on fixed fitted models and OOF predictions. The secondary signed-rank family contains 29 Holm-adjusted comparisons. Post hoc precision/recall/F1 summaries, merge/split candidates and symmetric F1 decomposition remain exploratory and are not added to that family.

Sequence removal uses the same fitted checkpoint after complete-examination preprocessing. It is not independently retrained ablation or naturally incomplete-acquisition validation. Merge/split candidates describe mask overlap topology. The F1 decomposition allocates a numerical difference between precision and recall terms, not an imaging mechanism.
