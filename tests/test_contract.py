import json
from pathlib import Path
import unittest

from scripts.check_release import check
from sgmf_unet.statistics import holm_adjust, paired_difference_bootstrap

ROOT = Path(__file__).resolve().parents[1]


class ContractTests(unittest.TestCase):
    def test_release_and_partitions(self):
        self.assertTrue(check()["passed"])

    def test_four_planned_one_executed(self):
        data = json.loads((ROOT / "configs/paper_execution.json").read_text())
        self.assertEqual(data["inner_partition_count"], 4)
        self.assertEqual(data["executed_inner_folds"], [0])
        self.assertEqual(data["max_epochs"], 22)

    def test_twenty_model_fold_selections(self):
        records = json.loads((ROOT / "provenance/epoch_selection.json").read_text())
        self.assertEqual(len(records), 20)
        self.assertTrue(all(r["inner_folds"] == [0] for r in records))

    def test_holm_adjustment(self):
        self.assertEqual(holm_adjust([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])

    def test_paired_bootstrap_rejects_mismatched_patients(self):
        with self.assertRaises(ValueError):
            paired_difference_bootstrap([{"patient_id": "a", "model": "full", "dice": 1},
                                         {"patient_id": "b", "model": "other", "dice": 0}],
                                        "full", "other", 1000, 2026, 0.95, metrics=["dice"])

    def test_original_scientific_components_preserved(self):
        import hashlib
        sources = json.loads((ROOT / "provenance/sources.json").read_text())
        for row in sources["components"]:
            self.assertEqual(hashlib.sha256((ROOT / row["destination"]).read_bytes()).hexdigest(), row["sha256"])


if __name__ == "__main__":
    unittest.main()
