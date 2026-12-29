# Third-party notices

[English](../README.md) · [中文](../README.zh-CN.md) · [Methods](methods.md) · [Figures and analyses](../README.md#figures-and-analyses) · [Reproduction guide](reproduction.md) · [Data sources](data-availability.md) · [Downloads](../DOWNLOADS.md)

See the [data sources](data-availability.md) for the MRI archive, its licence and the dataset paper.

Project software and documentation are licensed under MIT, as stated in the root [LICENSE](../LICENSE). The model/evaluation/statistics component sources are taken from the authors' supplementary code; their original bytes and source hashes are recorded in [provenance/sources.json](../configs/provenance/sources.json).

This repository imports, rather than vendors, PyTorch, MONAI, NumPy, SciPy, NiBabel and PyYAML. These packages retain their own licences and notices. Installing them does not relicense them under this project's MIT licence.

ISLES 2022 MRI and annotations are provided separately under CC BY 4.0 at <https://doi.org/10.5281/zenodo.7153326>. Cite:

Hernandez Petzsche MR, de la Rosa E, Hanning U, et al. ISLES 2022: A multi-center magnetic resonance imaging stroke lesion segmentation dataset. Scientific Data. 2022;9:762. <https://doi.org/10.1038/s41597-022-01875-5>

The source-table exports derive from evaluation on that dataset. Original images and annotations are not redistributed here. No pretrained third-party weights, manuscript PDFs, third-party figures or internal engineering history are included.
