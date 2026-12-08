import unittest

import torch

from sgmf_unet.models.sgmf_unet import SGMFUNet, ScaleWiseGuidedFusion


class ModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)

    def test_full_parameter_count(self):
        model = SGMFUNet()
        self.assertEqual(sum(p.numel() for p in model.parameters() if p.requires_grad), 39842462)

    def test_single_available_sequence(self):
        scores = torch.randn(2, 3, 4, 4, 4)
        available = torch.tensor([[True, False, False], [False, True, False]])
        weights = ScaleWiseGuidedFusion._masked_softmax(scores, available)
        self.assertTrue(torch.equal(weights[0, 0], torch.ones_like(weights[0, 0])))
        self.assertEqual(torch.count_nonzero(weights[0, 1:]), 0)
        self.assertTrue(torch.equal(weights[1, 1], torch.ones_like(weights[1, 1])))

    def test_multiple_available_sequences_sum_to_one(self):
        scores = torch.randn(1, 3, 4, 4, 4)
        weights = ScaleWiseGuidedFusion._masked_softmax(scores, torch.tensor([[True, False, True]]))
        torch.testing.assert_close(weights.sum(dim=1), torch.ones_like(weights[:, 0]))
        self.assertEqual(torch.count_nonzero(weights[:, 1]), 0)

    def test_all_absent_rejected(self):
        with self.assertRaises(ValueError):
            ScaleWiseGuidedFusion._masked_softmax(torch.randn(1, 3, 4, 4, 4), torch.zeros(1, 3, dtype=torch.bool))

    def test_bad_availability_shape_rejected(self):
        with self.assertRaises(ValueError):
            ScaleWiseGuidedFusion._masked_softmax(torch.randn(1, 3, 4, 4, 4), torch.ones(1, 2, dtype=torch.bool))

    def test_unavailable_features_do_not_change_context(self):
        torch.manual_seed(42)
        fusion = ScaleWiseGuidedFusion(8, 3, 3).eval()
        shared = torch.randn(1, 8, 4, 4, 4)
        features = [torch.randn(1, 3, 4, 4, 4) for _ in range(3)]
        available = torch.tensor([[True, False, True]])
        with torch.inference_mode():
            first = fusion(shared, features, available)
            features[1] = torch.randn_like(features[1]) * 100
            second = fusion(shared, features, available)
        for a, b in zip(first, second):
            torch.testing.assert_close(a, b, rtol=0, atol=0)
        self.assertEqual(tuple(first[1].shape), (1, 1, 4, 4, 4))
        self.assertEqual(tuple(first[2].shape), (1, 3, 4, 4, 4))
        self.assertEqual(tuple(first[3].shape), (1, 8, 4, 4, 4))

    def test_small_network_shapes_and_loss_gradient(self):
        from sgmf_unet.losses import CompositeLoss
        model = SGMFUNet(enc_channels=(4, 8, 12, 16, 24), mod_channels=(2, 3, 4, 5, 5))
        outputs = model(torch.randn(1, 3, 32, 32, 32))
        self.assertEqual(tuple(outputs["logits"].shape), (1, 2, 32, 32, 32))
        self.assertEqual(len(outputs["aux_logits"]), 2)
        self.assertEqual(len(outputs["guidance_maps"]), 5)
        criterion = CompositeLoss(guidance_weight=0.1, guidance_scale_weights=(0.1, 0.15, 0.2, 0.25, 0.3))
        loss = criterion(outputs, torch.randint(0, 2, (1, 1, 32, 32, 32)))
        self.assertTrue(torch.isfinite(loss))
        loss.backward()
        self.assertTrue(torch.isfinite(model.head.weight.grad).all())


if __name__ == "__main__":
    unittest.main()
