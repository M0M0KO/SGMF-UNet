"""Reproduce frozen paper statistics; no training, inference or new hypotheses."""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sgmf_unet.statistics import METRICS, build_confirmatory_statistics, paired_difference_bootstrap


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def assert_equal(actual, expected, path="root"):
    if isinstance(expected, dict):
        for key, value in expected.items():
            if key not in actual:
                raise AssertionError(f"{path}.{key}: missing")
            assert_equal(actual[key], value, f"{path}.{key}")
    elif isinstance(expected, list):
        if len(actual) != len(expected):
            raise AssertionError(f"{path}: different lengths")
        for i, (a, b) in enumerate(zip(actual, expected)):
            assert_equal(a, b, f"{path}[{i}]")
    elif isinstance(expected, (float, int)) and not isinstance(expected, bool):
        if not math.isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-12):
            raise AssertionError(f"{path}: {actual} != {expected}")
    elif actual != expected:
        raise AssertionError(f"{path}: {actual!r} != {expected!r}")


def harmonic_mean(p, r):
    return np.divide(2 * p * r, p + r, out=np.zeros_like(p), where=(p + r) != 0)


def decompose_f1(rows):
    by_subset = defaultdict(dict)
    for row in rows:
        by_subset[row["modality_subset"]][row["patient_id"]] = row
    patients = sorted(by_subset["dwi"])
    if len(patients) != 250 or set(patients) != set(by_subset["dwi+adc+flair"]):
        raise ValueError("Expected 250 paired patients")
    def values(subset, metric):
        return np.array([float(by_subset[subset][p][metric]) for p in patients])
    p0, r0 = values("dwi", "lesion_precision"), values("dwi", "lesion_recall")
    p1, r1 = values("dwi+adc+flair", "lesion_precision"), values("dwi+adc+flair", "lesion_recall")
    f0, f1 = values("dwi", "lesion_f1"), values("dwi+adc+flair", "lesion_f1")
    np.testing.assert_allclose(harmonic_mean(p0, r0), f0, rtol=0, atol=1e-14)
    np.testing.assert_allclose(harmonic_mean(p1, r1), f1, rtol=0, atol=1e-14)
    mixed_p, mixed_r = harmonic_mean(p1, r0), harmonic_mean(p0, r1)
    precision = ((mixed_p - f0) + (f1 - mixed_r)) / 2
    recall = ((mixed_r - f0) + (f1 - mixed_p)) / 2
    terms = np.column_stack([f1 - f0, precision, recall])
    np.testing.assert_allclose(terms[:, 1] + terms[:, 2], terms[:, 0], rtol=0, atol=1e-14)
    indices = np.random.default_rng(2026).integers(0, len(patients), size=(10000, len(patients)))
    means = terms[indices].mean(axis=1)
    result = {}
    names = ["total_f1_difference", "precision_contribution", "recall_contribution"]
    for i, name in enumerate(names):
        low, high = np.quantile(means[:, i], [0.025, 0.975])
        result[name] = {"mean": float(terms[:, i].mean()), "lower": float(low), "upper": float(high), "n_patients": len(patients)}
    if not np.all(means[:, 0] > 0):
        raise AssertionError("Unexpected nonpositive denominator in frozen decomposition")
    low, high = np.quantile(means[:, 1] / means[:, 0], [0.025, 0.975])
    result["precision_fraction_of_mean_difference"] = {
        "fraction": float(precision.mean() / terms[:, 0].mean()), "lower": float(low), "upper": float(high),
        "definition": "ratio of mean precision contribution to mean F1 difference, not mean patient-level fractions",
    }
    return result


def posthoc_effects(rows):
    subsets = ["dwi+adc", "dwi+flair", "adc+flair", "dwi", "adc", "flair"]
    metrics = ["lesion_precision", "lesion_recall", "lesion_f1"]
    results = []
    for subset in subsets:
        records = []
        for row in rows:
            if row["modality_subset"] in {"dwi+adc+flair", subset}:
                records.append({"patient_id": row["patient_id"], "model": "full" if row["modality_subset"] == "dwi+adc+flair" else "subset",
                                **{m: float(row[m]) for m in METRICS}})
        # The archived call draws for all ten metrics in their original order.
        estimates = paired_difference_bootstrap(records, "full", "subset", 10000, 2026, 0.95)
        for metric in metrics:
            full = [r[metric] for r in records if r["model"] == "full"]
            reduced = [r[metric] for r in records if r["model"] == "subset"]
            results.append({"subset": subset.upper(), "metric": metric, "full_mean": float(np.mean(full)),
                            "subset_mean": float(np.mean(reduced)), **estimates[metric]})
    return results


def component_counts():
    records = load_csv(ROOT / "source_tables/posthoc/component_patient_counts.csv")
    expected = load_csv(ROOT / "source_tables/posthoc/component_summary.csv")
    fields = [k for k in records[0] if k not in {"subject_id", "outer_fold", "model", "subset"}]
    groups = defaultdict(list)
    for record in records:
        groups[(record["model"], record["subset"])].append(record)
    results = []
    for row in expected:
        group = groups[(row["model"], row["subset"])]
        result = {"model": row["model"], "subset": row["subset"], "n_patients": len(group)}
        if len(group) != 250 or len({r["subject_id"] for r in group}) != 250:
            raise AssertionError("Expected 250 unique patients per component summary")
        for field in fields:
            total = sum(int(r[field]) for r in group)
            result[field + "_total"] = total
            result[field + "_patient_mean"] = total / len(group)
            assert_equal(total, int(row[field + "_total"]))
            assert_equal(total / len(group), float(row[field + "_patient_mean"]))
        results.append(result)
    return results


def reproduce(output):
    from scripts.crosscheck import audit
    audit(ROOT / "source_tables")
    output = Path(output).resolve()
    if output == ROOT or ROOT / "source_tables" in [output, *output.parents]:
        raise ValueError("Choose an output directory outside source_tables")
    output.mkdir(parents=True, exist_ok=True)
    records = load_json(ROOT / "source_tables/full_records.json")
    config = load_json(ROOT / "configs/statistics.json")
    models = ["monai_unet", "segresnet", "sgmf_unet", "swinunetr"]
    actual = build_confirmatory_statistics(records, models, "sgmf_unet", config)
    expected = load_json(ROOT / "source_tables/expected/confirmatory_statistics.json")
    assert_equal(actual, expected)
    rows = load_csv(ROOT / "source_tables/SGMF_UNet_Sequence_Removal_Metrics.csv")
    f1 = decompose_f1(rows)
    assert_equal(f1, load_json(ROOT / "source_tables/expected/f1_decomposition.json"))
    posthoc = posthoc_effects(rows)
    assert_equal(posthoc, load_json(ROOT / "source_tables/expected/posthoc_paired_effects.json"))
    counts = component_counts()
    artifacts = {"confirmatory_statistics.json": actual, "f1_decomposition.json": f1,
                 "posthoc_paired_effects.json": posthoc, "component_summary.json": counts}
    for name, value in artifacts.items():
        (output / name).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    report = {"passed": True, "n_full_records": len(records), "n_subset_records": len(rows),
              "secondary_hypotheses": actual["secondary_wilcoxon_holm"]["n_hypotheses"],
              "n_posthoc_effects": len(posthoc), "component_groups": len(counts),
              "bootstrap_samples": 10000, "seed": 2026,
              "scope": "frozen-result reproduction, not training or mask re-evaluation"}
    (output / "verification.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, default=ROOT / "outputs/reproduction")
    args = parser.parse_args()
    print(json.dumps(reproduce(args.output_root), indent=2))
