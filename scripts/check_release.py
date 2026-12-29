"""Validate the public payload, patient splits and actual execution contract."""
from __future__ import annotations

import csv
import json
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


sys.path.insert(0, str(ROOT))


def check():
    manifest = json.loads((ROOT / "provenance/release_manifest.json").read_text())
    for name in manifest["files"]:
        path = (ROOT / name).resolve()
        if ROOT not in path.parents:
            raise AssertionError("Unsafe manifest path")
        if not path.is_file():
            raise AssertionError(f"Missing release file: {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != manifest["files"][name]:
            raise ValueError("Digest mismatch: " + name)
    with (ROOT / "source_tables/SGMF_UNet_Training_Partitions.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    groups = defaultdict(lambda: defaultdict(set))
    for row in rows:
        groups[int(row["outer_fold"])][row["partition"]].add(row["subject_id"])
    test_counts = Counter()
    summaries = {}
    for fold, partitions in sorted(groups.items()):
        summaries[fold] = {k: len(v) for k, v in partitions.items()}
        test = partitions["outer_test"]
        train = partitions["inner_training"]
        validation = partitions["inner_validation"]
        development = train | validation
        assert (len(test), len(train), len(validation), len(development)) == (50, 150, 50, 200)
        assert not (train & validation or test & development)
        assert train | validation == development
        test_counts.update(test)
    assert len(groups) == 5 and len(test_counts) == 250 and set(test_counts.values()) == {1}
    execution = json.loads((ROOT / "configs/paper_execution.json").read_text())
    assert execution["inner_partition_count"] == 4 and execution["executed_inner_folds"] == [0]
    from scripts.crosscheck import audit
    audit(ROOT / "source_tables")
    selections = json.loads((ROOT / "provenance/epoch_selection.json").read_text())
    assert len(selections) == 20
    assert len({(r["model"], r["outer_fold"]) for r in selections}) == 20
    assert all(r["inner_folds"] == [0] and not r["outer_test_consulted"] for r in selections)
    assert all(1 <= r["refit_epochs"] <= 22 for r in selections)
    return {"passed": True, "files_checked": len(manifest["files"]), "patients": 250,
            "outer_folds": 5, "executed_inner_folds": [0], "selections": 20, "partition_counts": summaries}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
