# Native commands

[README](../README.md)

Run `python -B run.py prepare --out ../native` from the repository root, then change to `../native`. References to the root in the original commands below mean the restored directory. Training and external inputs are outside the default workflow.

### Environment and commands

Run these commands from the repository root with Python 3.11 or 3.12.

```bash
python -m pip install -r requirements.txt
python scripts/check_release.py
python scripts/reproduce.py --output-root outputs/reproduction
```

### Expected output

Recomputed statistics and `verification.json` are written to `outputs/reproduction/`. Run the model example and software tests separately.

```bash
python examples/model_smoke.py
python -m unittest discover -s tests -v
```

The model example uses random inputs and randomly initialised weights, checking output shapes, availability masking and **39,842,462** trainable parameters. Recorded training dependencies and the separate release-check environment are described in the [reproduction guide](../docs/reproduction.md).

[Release checks](https://github.com/M0M0KO/SGMF-UNet/actions/workflows/checks.yml) · [Verification dependencies](../configs/environment/verification-requirements.txt)

### Redraw the manuscript figures

The quantitative preview is an independent redraw. Architecture sources are listed separately. Use python run.py verify to check score grids, fold assignments and patient identities without fitting.

```bash
python run.py reproduce
```

