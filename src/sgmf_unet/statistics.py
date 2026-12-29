"""Prespecified patient-level uncertainty and paired comparisons."""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Iterable, Sequence

import numpy as np
from scipy.stats import wilcoxon


METRICS = ("dice", "hd95_mm", "assd_mm", "nsd", "precision", "recall", "lesion_precision", "lesion_recall", "lesion_f1", "absolute_volume_error_ml")
HIGHER_IS_BETTER = {"dice", "nsd", "precision", "recall", "lesion_precision", "lesion_recall", "lesion_f1"}
LOWER_IS_BETTER = {"hd95_mm", "assd_mm", "absolute_volume_error_ml"}


def patient_bootstrap(
    records: Sequence[dict[str, Any]], samples: int, seed: int, confidence_level: float
) -> dict[str, Any]:
    if not records or samples < 1000:
        raise ValueError("bootstrap requires patient records and at least 1000 resamples")
    models = {str(record["model"]) for record in records}
    if len(models) != 1:
        raise ValueError("patient_bootstrap accepts exactly one model at a time")
    if len({str(record["patient_id"]) for record in records}) != len(records):
        raise ValueError("patient_bootstrap requires unique patients")
    rng = np.random.default_rng(seed)
    alpha = 1.0 - confidence_level
    result: dict[str, Any] = {"method": "patient_percentile_bootstrap", "samples": samples, "seed": seed}
    for metric in METRICS:
        values = np.asarray([record[metric] for record in records], dtype=float)
        if not np.isfinite(values).all():
            raise ValueError(f"non-finite patient values for {metric}")
        indices = rng.integers(0, len(values), size=(samples, len(values)))
        means = values[indices].mean(axis=1)
        result[metric] = {
            "estimate": float(values.mean()),
            "mean": float(values.mean()),
            "standard_deviation": float(values.std(ddof=1)) if len(values) > 1 else 0.0,
            "median": float(np.median(values)),
            "iqr": [float(np.quantile(values, 0.25)), float(np.quantile(values, 0.75))],
            "lower": float(np.quantile(means, alpha / 2.0)),
            "upper": float(np.quantile(means, 1.0 - alpha / 2.0)),
            "confidence_level": confidence_level,
            "n_patients": len(values),
            "n_boundary_penalties": sum(
                record["metric_status"]["boundary"].startswith("penalized") for record in records
            ) if metric in {"hd95_mm", "assd_mm"} else 0,
        }
    return result


def paired_difference_bootstrap(
    records: Iterable[dict[str, Any]], reference_model: str, comparator_model: str,
    samples: int, seed: int, confidence_level: float,
    metrics: Sequence[str] = METRICS,
) -> dict[str, Any]:
    by_model: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for record in records:
        patient = str(record["patient_id"])
        model = str(record["model"])
        if patient in by_model[model]:
            raise ValueError(f"duplicate patient {patient} for model {model}")
        by_model[model][patient] = record
    patients = sorted(by_model.get(reference_model, {}))
    if not patients or set(patients) != set(by_model.get(comparator_model, {})):
        raise ValueError("paired bootstrap requires identical nonempty patient sets")
    rng = np.random.default_rng(seed)
    alpha = 1.0 - confidence_level
    output = {
        "method": "paired_patient_percentile_bootstrap", "samples": samples,
        "seed": seed, "confidence_level": confidence_level,
        "direction_convention": "positive_favors_reference_model",
    }
    for metric in metrics:
        sign = 1.0 if metric in HIGHER_IS_BETTER else -1.0
        if metric not in HIGHER_IS_BETTER | LOWER_IS_BETTER:
            raise ValueError(f"metric has no declared effect direction: {metric}")
        differences = np.asarray([
            sign * (
                by_model[reference_model][patient][metric]
                - by_model[comparator_model][patient][metric]
            )
            for patient in patients
        ], dtype=float)
        indices = rng.integers(0, len(patients), size=(samples, len(patients)))
        estimates = differences[indices].mean(axis=1)
        output[metric] = {
            "mean_paired_difference": float(differences.mean()),
            "median_paired_difference": float(np.median(differences)),
            "lower": float(np.quantile(estimates, alpha / 2.0)),
            "upper": float(np.quantile(estimates, 1.0 - alpha / 2.0)),
            "n_pairs": len(patients),
            "direction": "positive_favors_reference_model",
        }
    return output


def clustered_small_lesion_bootstrap(
    records: Sequence[dict[str, Any]], samples: int, seed: int, confidence_level: float,
) -> dict[str, Any]:
    """Bootstrap a component recall while resampling its parent patients."""
    if samples < 1000:
        raise ValueError("small-lesion bootstrap requires at least 1000 resamples")
    if not records or len({str(record["patient_id"]) for record in records}) != len(records):
        raise ValueError("small-lesion bootstrap requires unique patient records")
    hits = np.asarray([record["small_lesion_hits"] for record in records], dtype=int)
    counts = np.asarray([record["small_lesion_count"] for record in records], dtype=int)
    if np.any(hits < 0) or np.any(counts < hits) or int(counts.sum()) == 0:
        raise ValueError("small-lesion component counts are invalid or empty")
    rng = np.random.default_rng(seed)
    indices = rng.integers(0, len(records), size=(samples, len(records)))
    sampled_hits, sampled_counts = hits[indices].sum(axis=1), counts[indices].sum(axis=1)
    valid = sampled_counts > 0
    estimates = sampled_hits[valid] / sampled_counts[valid]
    alpha = 1.0 - confidence_level
    return {
        "method": "patient_clustered_component_bootstrap",
        "samples": samples,
        "valid_samples": int(valid.sum()),
        "seed": seed,
        "confidence_level": confidence_level,
        "hits": int(hits.sum()),
        "count": int(counts.sum()),
        "estimate": float(hits.sum() / counts.sum()),
        "lower": float(np.quantile(estimates, alpha / 2.0)),
        "upper": float(np.quantile(estimates, 1.0 - alpha / 2.0)),
        "unit": "connected_lesion_component_with_patient_clustered_resampling",
    }


def build_confirmatory_statistics(
    records: Sequence[dict[str, Any]], models: Sequence[str], reference_model: str,
    statistics_config: dict[str, Any],
) -> dict[str, Any]:
    expected_models = set(models)
    if {str(record["model"]) for record in records} != expected_models:
        raise ValueError("records do not contain the expected model set")
    samples = int(statistics_config["bootstrap_samples"])
    seed = int(statistics_config["bootstrap_seed"])
    confidence = float(statistics_config["confidence_level"])
    bootstrap = {
        model: patient_bootstrap(
            [record for record in records if record["model"] == model],
            samples=samples, seed=seed, confidence_level=confidence,
        )
        for model in sorted(models)
    }
    primary_comparator = statistics_config["primary_comparator"]
    primary_metric = statistics_config["primary_metric"]
    primary_bootstrap = paired_difference_bootstrap(
        records, reference_model, primary_comparator,
        samples=samples, seed=seed, confidence_level=confidence,
        metrics=[primary_metric],
    )
    wilcoxon_sensitivity = paired_wilcoxon_family(
        records, reference_model,
        comparisons=[(primary_comparator, primary_metric)],
        adjustment="none",
        zero_method=statistics_config["wilcoxon_zero_method"],
        alternative=statistics_config["wilcoxon_alternative"],
    )
    exclusions = {tuple(item) for item in statistics_config["secondary_exclusions"]}
    secondary_family = [
        (comparator, metric)
        for comparator in statistics_config["secondary_comparators"]
        for metric in statistics_config["secondary_metrics"]
        if (comparator, metric) not in exclusions
    ]
    secondary_wilcoxon = paired_wilcoxon_family(
        records, reference_model, comparisons=secondary_family, adjustment="holm",
        zero_method=statistics_config["wilcoxon_zero_method"],
        alternative=statistics_config["wilcoxon_alternative"],
    )
    secondary_effects = {}
    for comparator, metric in secondary_family:
        comparator_effects = secondary_effects.setdefault(comparator, {})
        effect = paired_difference_bootstrap(
            records, reference_model, comparator,
            samples=samples, seed=seed, confidence_level=confidence,
            metrics=[metric],
        )
        comparator_effects[metric] = effect[metric]
    small_lesion = {
        model: clustered_small_lesion_bootstrap(
            [record for record in records if record["model"] == model],
            samples=samples, seed=seed, confidence_level=confidence,
        )
        for model in sorted(models)
    }
    return {
        "descriptive_bootstrap": bootstrap,
        "primary_paired_bootstrap": {
            "reference": reference_model,
            "comparator": primary_comparator,
            "metric": primary_metric,
            "estimand": statistics_config["primary_estimand"],
            "inference": statistics_config["primary_inference"],
            "result": primary_bootstrap[primary_metric],
            "method": primary_bootstrap["method"],
            "samples": samples,
            "seed": seed,
            "confidence_level": confidence,
            "direction_convention": "positive_favors_reference_model",
        },
        "wilcoxon_sensitivity": wilcoxon_sensitivity,
        "secondary_wilcoxon_holm": secondary_wilcoxon,
        "secondary_paired_bootstrap": {
            "method": "paired_patient_percentile_bootstrap",
            "estimand": "mean_patient_level_paired_difference",
            "samples": samples,
            "seed": seed,
            "confidence_level": confidence,
            "direction_convention": "positive_favors_reference_model",
            "effects": secondary_effects,
        },
        "small_lesion_recall": small_lesion,
        "empty_mask_policy": statistics_config["empty_mask_policy"],
        "frozen_statistics_config": statistics_config,
        "estimands": {
            "primary_paired_bootstrap": "mean_patient_level_paired_difference",
            "wilcoxon": "signed_rank_location_shift_sensitivity_analysis",
        },
    }


def holm_adjust(p_values: Sequence[float]) -> list[float]:
    order = np.argsort(np.asarray(p_values))
    adjusted = np.empty(len(p_values), dtype=float)
    running = 0.0
    for rank, original_index in enumerate(order):
        running = max(running, (len(p_values) - rank) * float(p_values[original_index]))
        adjusted[original_index] = min(1.0, running)
    return adjusted.tolist()


def paired_wilcoxon_family(
    records: Iterable[dict[str, Any]], reference_model: str,
    comparisons: Sequence[tuple[str, str]], adjustment: str,
    zero_method: str = "pratt", alternative: str = "two-sided",
) -> dict[str, Any]:
    if adjustment not in {"none", "holm"}:
        raise ValueError("adjustment must be none or holm")
    by_model: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for record in records:
        patient = str(record["patient_id"])
        model = str(record["model"])
        if patient in by_model[model]:
            raise ValueError(f"duplicate patient {patient} for model {model}")
        by_model[model][patient] = record
    if reference_model not in by_model:
        raise ValueError("reference model is absent")
    requested_comparisons = list(comparisons)
    results = []
    raw_p = []
    reference_ids = set(by_model[reference_model])
    if not requested_comparisons or len(set(requested_comparisons)) != len(requested_comparisons):
        raise ValueError("Wilcoxon family must contain unique prespecified comparisons")
    for comparator, metric in requested_comparisons:
        if comparator not in by_model or comparator == reference_model:
            raise ValueError("invalid Wilcoxon comparator")
        if set(by_model[comparator]) != reference_ids:
            raise ValueError("paired comparisons require identical patient sets")
        reference = np.asarray([by_model[reference_model][patient][metric] for patient in sorted(reference_ids)])
        other = np.asarray([by_model[comparator][patient][metric] for patient in sorted(reference_ids)])
        sign = 1.0 if metric in HIGHER_IS_BETTER else -1.0
        difference = sign * (reference - other)
        test = 1.0 if np.all(difference == 0.0) else float(
            wilcoxon(reference, other, zero_method=zero_method, alternative=alternative).pvalue
        )
        results.append({
            "reference": reference_model,
            "comparator": comparator,
            "metric": metric,
            "n_pairs": len(reference),
            "median_paired_difference": float(np.median(difference)),
            "p_raw": test,
        })
        raw_p.append(test)
    adjusted = holm_adjust(raw_p) if adjustment == "holm" else raw_p
    p_field = "p_holm" if adjustment == "holm" else "p_sensitivity"
    for comparison, value in zip(results, adjusted):
        comparison[p_field] = value
    return {
        "method": "paired_wilcoxon", "zero_method": zero_method,
        "alternative": alternative,
        "adjustment": adjustment, "n_hypotheses": len(results),
        "comparisons": results,
    }
