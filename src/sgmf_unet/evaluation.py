"""Original-space prediction output and patient-level segmentation metrics."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

import nibabel as nib
import numpy as np
from nibabel.processing import resample_from_to
from scipy import ndimage
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching


EMPTY_MASK_POLICY = "field_of_view_diagonal_penalty"


def save_original_space_prediction(
    prediction: np.ndarray,
    processed_affine: np.ndarray,
    reference_nifti: str | Path,
    destination: str | Path,
) -> Path:
    """Nearest-neighbour resample a binary prediction to its source grid."""
    reference = nib.load(str(reference_nifti))
    binary = np.asarray(prediction).squeeze().astype(np.uint8)
    processed = nib.Nifti1Image(binary, np.asarray(processed_affine, dtype=float))
    restored = resample_from_to(processed, (reference.shape[:3], reference.affine), order=0)
    restored_data = (np.asarray(restored.dataobj) > 0).astype(np.uint8)
    header = reference.header.copy()
    header.set_data_dtype(np.uint8)
    output = nib.Nifti1Image(restored_data, reference.affine, header=header)
    output.set_qform(reference.get_qform(), int(reference.header["qform_code"]))
    output.set_sform(reference.get_sform(), int(reference.header["sform_code"]))
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    nib.save(output, str(destination))
    return destination


def _directed_boundary_distances(
    prediction: np.ndarray, target: np.ndarray, spacing: Sequence[float]
) -> tuple[np.ndarray, np.ndarray]:
    structure = ndimage.generate_binary_structure(3, 1)
    pred_surface = prediction ^ ndimage.binary_erosion(prediction, structure=structure, border_value=0)
    target_surface = target ^ ndimage.binary_erosion(target, structure=structure, border_value=0)
    to_pred = ndimage.distance_transform_edt(~pred_surface, sampling=spacing)
    to_target = ndimage.distance_transform_edt(~target_surface, sampling=spacing)
    return to_target[pred_surface], to_pred[target_surface]


def _lesion_metrics(
    prediction: np.ndarray, target: np.ndarray, iou_threshold: float,
    voxel_volume_ml: float, small_lesion_threshold_ml: float,
) -> tuple[float, float, float, int, int]:
    six_connected = ndimage.generate_binary_structure(3, 1)
    pred_labels, pred_count = ndimage.label(prediction, structure=six_connected)
    target_labels, target_count = ndimage.label(target, structure=six_connected)
    if pred_count == 0 and target_count == 0:
        return 1.0, 1.0, 1.0, 0, 0
    if pred_count == 0 or target_count == 0:
        if target_count:
            small_targets = sum(
                (target_labels == index).sum() * voxel_volume_ml < small_lesion_threshold_ml
                for index in range(1, target_count + 1)
            )
            small_hits = 0
        else:
            small_targets, small_hits = 0, 0
        return 0.0, 0.0, 0.0, small_targets, small_hits
    iou = np.zeros((target_count, pred_count), dtype=float)
    for target_index in range(1, target_count + 1):
        target_component = target_labels == target_index
        for pred_index in range(1, pred_count + 1):
            pred_component = pred_labels == pred_index
            intersection = np.logical_and(target_component, pred_component).sum()
            union = np.logical_or(target_component, pred_component).sum()
            iou[target_index - 1, pred_index - 1] = intersection / union if union else 0.0
    acceptable = csr_matrix(iou >= iou_threshold)
    matching = maximum_bipartite_matching(acceptable, perm_type="column")
    true_positives = int((matching >= 0).sum())
    precision = true_positives / pred_count
    recall = true_positives / target_count
    f1 = 2.0 * precision * recall / (precision + recall) if precision + recall else 0.0
    small_target_rows = [
        index - 1 for index in range(1, target_count + 1)
        if (target_labels == index).sum() * voxel_volume_ml < small_lesion_threshold_ml
    ]
    # Component-level small-lesion detection is intentionally independent of
    # the global one-to-one lesion matching. A small reference lesion is hit
    # when any predicted component reaches the frozen IoU threshold.
    small_hits = sum(bool(np.any(iou[row] >= iou_threshold)) for row in small_target_rows)
    return float(precision), float(recall), float(f1), len(small_target_rows), int(small_hits)


def patient_metrics(
    prediction: np.ndarray,
    target: np.ndarray,
    spacing: Sequence[float],
    lesion_match_iou_threshold: float = 0.10,
    nsd_tolerance_mm: float = 1.0,
    small_lesion_threshold_ml: float = 5.0,
) -> dict[str, Any]:
    prediction = np.asarray(prediction, dtype=bool)
    target = np.asarray(target, dtype=bool)
    if prediction.shape != target.shape or prediction.ndim != 3:
        raise ValueError("prediction and target must be same-shaped 3-D masks")
    intersection = int(np.logical_and(prediction, target).sum())
    pred_count, target_count = int(prediction.sum()), int(target.sum())
    dice = 1.0 if pred_count + target_count == 0 else 2.0 * intersection / (pred_count + target_count)
    precision = 1.0 if pred_count == 0 and target_count == 0 else intersection / pred_count if pred_count else 0.0
    # The frozen empty-reference convention distinguishes a correct both-empty
    # case (recall 1) from a false-positive unilateral-empty case (recall 0).
    recall = (
        1.0 if pred_count == 0 and target_count == 0
        else intersection / target_count if target_count
        else 0.0
    )
    if pred_count and target_count:
        pred_to_target, target_to_pred = _directed_boundary_distances(prediction, target, spacing)
        pooled = np.concatenate((pred_to_target, target_to_pred))
        hd95 = float(np.percentile(pooled, 95))
        assd = float((pred_to_target.mean() + target_to_pred.mean()) / 2.0)
        nsd = float(
            ((pred_to_target <= nsd_tolerance_mm).sum() + (target_to_pred <= nsd_tolerance_mm).sum())
            / (len(pred_to_target) + len(target_to_pred))
        )
        boundary_status = "computed"
    elif not pred_count and not target_count:
        hd95, assd, nsd, boundary_status = 0.0, 0.0, 1.0, "zero_for_both_empty"
    else:
        penalty = float(np.linalg.norm((np.asarray(prediction.shape) - 1) * np.asarray(spacing)))
        hd95 = assd = penalty
        nsd = 0.0
        boundary_status = "penalized_empty_prediction" if not pred_count else "penalized_empty_reference"
    voxel_volume_ml = float(np.prod(np.asarray(spacing, dtype=float))) / 1000.0
    lesion_precision, lesion_recall, lesion_f1, small_lesion_count, small_lesion_hits = _lesion_metrics(
        prediction, target, lesion_match_iou_threshold,
        voxel_volume_ml, small_lesion_threshold_ml,
    )
    small_lesion_recall = small_lesion_hits / small_lesion_count if small_lesion_count else None
    absolute_volume_error_ml = abs(pred_count - target_count) * voxel_volume_ml
    return {
        "dice": float(dice),
        "hd95_mm": hd95,
        "assd_mm": assd,
        "nsd": nsd,
        "precision": float(precision),
        "recall": float(recall),
        "lesion_precision": lesion_precision,
        "lesion_recall": lesion_recall,
        "lesion_f1": lesion_f1,
        "small_lesion_recall": small_lesion_recall,
        "small_lesion_count": small_lesion_count,
        "small_lesion_hits": small_lesion_hits,
        "absolute_volume_error_ml": float(absolute_volume_error_ml),
        "metric_status": {
            "boundary": boundary_status,
            "lesion": "both_empty" if not pred_count and not target_count else "unilateral_empty" if not pred_count or not target_count else "computed",
            "small_lesion_recall": "computed" if small_lesion_recall is not None else "not_in_small_lesion_stratum",
        },
        "empty_mask_policy": EMPTY_MASK_POLICY,
        "empty_reference_voxel_recall_policy": "zero_when_reference_empty_and_prediction_nonempty",
    }
