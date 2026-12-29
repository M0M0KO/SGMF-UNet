"""Check all frozen score identities against the five held-out partitions."""
from pathlib import Path
import csv
import json
import math
from itertools import product


def require(ok, message):
    if not ok:
        raise ValueError(message)


def audit(root):
    def load(name):
        with (root / ("SGMF_UNet_" + name + ".csv")).open(encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))

    assignments = load("Outer_Fold_Assignments")
    folds = {r["subject_id"]: int(r["outer_fold"]) for r in assignments}
    require(len(folds) == len(assignments) == 250 and all(folds), "Invalid assignments")
    require(set(folds.values()) == set(range(5)), "Unexpected fold IDs")
    partitions = load("Training_Partitions")
    roles = {(r["subject_id"], int(r["outer_fold"])): r["partition"] for r in partitions}
    require(len(roles) == len(partitions) and set(roles) == set(product(folds, range(5))),
            "Duplicate or missing partition")
    for (subject, fold), role in roles.items():
        require(role in {"inner_training", "inner_validation", "outer_test"}
                and (role == "outer_test") == (fold == folds[subject]), "Test fold mismatch")

    patients = {}
    def index(rows, field, expected):
        result = {}
        for row in rows:
            subject, patient = row["subject_id"], row["patient_id"]
            require(subject in folds and int(row["outer_fold"]) == folds[subject], "Wrong fold")
            require(patient and patients.setdefault(subject, patient) == patient, "Patient mismatch")
            key = subject, row[field]
            require(key not in result, "Duplicate score")
            require(0 <= float(row["dice"]) <= 1, "Invalid Dice")
            result[key] = row
        require(set(result) == set(product(folds, expected)), "Incomplete score grid")
        return result

    models = ["monai_unet", "segresnet", "sgmf_unet", "swinunetr"]
    full = "dwi+adc+flair"
    left = index(load("Full_Modality_Metrics"), "model", models)
    right = index(json.loads((root / "full_records.json").read_text()), "model", models)
    subsets = index(load("Sequence_Removal_Metrics"), "modality_subset",
                    [full, "dwi+adc", "dwi+flair", "adc+flair", "dwi", "adc", "flair"])
    require(len(set(patients.values())) == 250, "Patient assigned more than once")
    require(all(r["model"] == "sgmf_unet" for r in subsets.values()), "Unexpected subset model")
    for key, row in left.items():
        require(row["modality_subset"] == "+".join(right[key]["modality_subset"]) == full, "Wrong modalities")
        for other in [right[key]] + ([subsets[key[0], full]] if key[1] == "sgmf_unet" else []):
            for field in ("dice", "nsd", "precision", "recall", "lesion_f1", "hd95_mm", "assd_mm"):
                require(math.isclose(float(row[field]), float(other[field]), rel_tol=0, abs_tol=1e-10),
                        "Inconsistent " + field)
    return {"patients": 250, "full": len(left), "subsets": len(subsets), "partitions": len(roles)}


if __name__ == "__main__":
    print(audit(Path(__file__).resolve().parents[1] / "source_tables"))
