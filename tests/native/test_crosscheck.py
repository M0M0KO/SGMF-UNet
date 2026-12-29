import csv
import shutil
import tempfile
import unittest
from pathlib import Path

from scripts.crosscheck import audit


class CrossChecks(unittest.TestCase):
    def test_rejects_corruption(self):
        for name, key, value in [
            ("Full_Modality_Metrics", "dice", "-1"),
            ("Sequence_Removal_Metrics", "outer_fold", "9"),
            ("Training_Partitions", "partition", "unknown"),
            ("Outer_Fold_Assignments", "subject_id", ""),
        ]:
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp) / "tables"
                shutil.copytree(Path(__file__).resolve().parents[1] / "source_tables", root)
                path = root / ("SGMF_UNet_" + name + ".csv")
                with path.open(encoding="utf-8-sig") as f:
                    rows = list(csv.DictReader(f))
                rows[0][key] = value
                with path.open("w", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=rows[0])
                    w.writeheader()
                    w.writerows(rows)
                with self.assertRaises(ValueError):
                    audit(root)
