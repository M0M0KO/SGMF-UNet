"""Random-input structural check of the full published-width model."""
import json
from pathlib import Path
import sys

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sgmf_unet.models import SGMFUNet

torch.manual_seed(42)
torch.set_num_threads(1)
model = SGMFUNet().eval()
parameters = sum(p.numel() for p in model.parameters() if p.requires_grad)
assert parameters == 39842462
with torch.inference_mode():
    inputs = torch.randn(1, 3, 32, 32, 32)
    outputs = model(inputs, torch.tensor([[True, False, True]]))
assert tuple(outputs["logits"].shape) == (1, 2, 32, 32, 32)
assert len(outputs["guidance_maps"]) == 5
for weights in outputs["modality_weights"]:
    assert torch.count_nonzero(weights[:, 1]) == 0
    torch.testing.assert_close(weights.sum(dim=1), torch.ones_like(weights[:, 0]))
print(json.dumps({"trainable_parameters": parameters, "logits": list(outputs["logits"].shape),
                  "scope": "random-input software check; no trained weights or patient inference"}, indent=2))
