import unittest

import numpy as np

from sgmf_unet.evaluation import patient_metrics


class EvaluationTests(unittest.TestCase):
    def test_perfect_prediction(self):
        mask = np.zeros((8, 8, 8), dtype=bool)
        mask[1:4, 1:4, 1:4] = True
        result = patient_metrics(mask, mask, (1, 1, 1))
        for metric in ["dice", "nsd", "precision", "recall", "lesion_f1"]:
            self.assertEqual(result[metric], 1)
        self.assertEqual(result["assd_mm"], 0)
        self.assertEqual(result["small_lesion_hits"], 1)

    def test_both_empty(self):
        mask = np.zeros((8, 8, 8), dtype=bool)
        result = patient_metrics(mask, mask, (1, 1, 1))
        self.assertEqual(result["dice"], 1)
        self.assertEqual(result["recall"], 1)
        self.assertEqual(result["small_lesion_count"], 0)

    def test_empty_prediction_penalty(self):
        empty = np.zeros((8, 8, 8), dtype=bool)
        reference = empty.copy()
        reference[1:3, 1:3, 1:3] = True
        result = patient_metrics(empty, reference, (1, 1, 1))
        self.assertEqual(result["dice"], 0)
        self.assertTrue(result["metric_status"]["boundary"].startswith("penalized"))
        self.assertEqual(result["small_lesion_hits"], 0)

    def test_false_positive_empty_reference_recall(self):
        empty = np.zeros((8, 8, 8), dtype=bool)
        prediction = empty.copy()
        prediction[1:3, 1:3, 1:3] = True
        self.assertEqual(patient_metrics(prediction, empty, (1, 1, 1))["recall"], 0)

    def test_non_one_to_one_small_component_rule(self):
        reference = np.zeros((8, 8, 8), dtype=bool)
        reference[1:3, 1:3, 1:3] = True
        reference[4:6, 1:3, 1:3] = True
        prediction = np.zeros_like(reference)
        prediction[1:6, 1:3, 1:3] = True
        result = patient_metrics(prediction, reference, (1, 1, 1))
        self.assertEqual(result["small_lesion_count"], 2)
        self.assertEqual(result["small_lesion_hits"], 2)
        self.assertEqual(result["lesion_recall"], 0.5)

    def test_strict_small_volume_threshold(self):
        mask = np.ones((5, 5, 5), dtype=bool)
        result = patient_metrics(mask, mask, (2, 2, 10))
        self.assertEqual(result["small_lesion_count"], 0)

    def test_mismatched_grid_rejected(self):
        with self.assertRaises(ValueError):
            patient_metrics(np.zeros((3, 3, 3)), np.zeros((4, 4, 4)), (1, 1, 1))


if __name__ == "__main__":
    unittest.main()
