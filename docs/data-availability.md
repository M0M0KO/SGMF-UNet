# Data sources and access

[English](../README.md) · [中文](../README.zh-CN.md) · [Methods](methods.md) · [Figures and analyses](../README.md#figures-and-analyses) · [Reproduction guide](reproduction.md) · **Data sources** · [Downloads](../DOWNLOADS.md)

## Original dataset

ISLES 2022 public training dataset, version 2.3, Zenodo record 7153326:

- Dataset: <https://doi.org/10.5281/zenodo.7153326>
- Dataset paper: <https://doi.org/10.1038/s41597-022-01875-5>
- Provider licence: Creative Commons Attribution 4.0 International.
- Provider archive MD5: `302ee280373cdd5c190ab763d72a7a50`.

Original MRI and reference masks are obtained from the provider and are not bundled in this repository. Follow the provider's terms and cite the dataset paper. The study evaluates the 250 annotated public training cases, not the hidden challenge test set or an independent external cohort.

## Included derived materials

[source_tables](../data) contains previously exported patient-model scores (1,000 full-input records), sequence-subset scores (1,750 records), public-case outer and executed inner assignments, component-count summaries and the post hoc F1 decomposition. Full-input SGMF records appear in both score files and are not independent repeated observations. Identifiers are public ISLES identifiers.

[full_records.json](../data/reference/full_records.json) preserves the frozen score order and includes evaluation-status fields needed by the original statistics function. Internal paths, checkpoint records and hospital identity mappings are not included. Provenance records document its whitelist export.

Derived masks are not duplicated in this code repository. The manuscript's Additional file 2 contains native-grid predictions together with the corresponding score exports. No original MRI or reference masks are included in that supplementary archive.

## Unavailable materials

The original five outer-refit checkpoints are not included. The repository therefore supports frozen-result reproduction and model/software inspection, not reconstruction of those historical predictions from MRI. Longer-budget exploratory runs are separate and their weights are not substituted.

The project MIT licence applies to software and project documentation. It does not replace ISLES provider rights or third-party package licences. Dataset-derived materials should be used with the dataset attribution and applicable source terms.
