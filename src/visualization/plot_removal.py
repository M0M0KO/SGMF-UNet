"""Independent redraw of paired Dice loss from the frozen sequence grid."""
import argparse
import csv
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.crosscheck import audit
from sgmf_unet.statistics import METRICS, paired_difference_bootstrap


def effects():
    audit(ROOT / "source_tables")
    with (ROOT / "source_tables/SGMF_UNet_Sequence_Removal_Metrics.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    for subset in ("dwi+adc", "dwi+flair", "adc+flair", "dwi", "adc", "flair"):
        records = [{"patient_id": r["patient_id"],
                    "model": "subset" if r["modality_subset"] == subset else "full",
                    **{m: float(r[m]) for m in METRICS}}
                   for r in rows if r["modality_subset"] in ("dwi+adc+flair", subset)]
        item = paired_difference_bootstrap(records, "full", "subset", 10000, 2026, .95)["dice"]
        yield subset.upper(), item["mean_paired_difference"], item["lower"], item["upper"]


def draw(path):
    fig, ax = plt.subplots(figsize=(7, 3.6), layout="constrained")
    ax.axvline(0, color="0.7", linestyle="--")
    for i, (label, mean, lo, hi) in enumerate(effects()):
        ax.errorbar(mean, label, xerr=[[mean-lo], [hi-mean]], fmt="o", color="#046b73", capsize=4)
        print(label, mean, lo, hi)
    ax.invert_yaxis()
    ax.set_xlabel("Dice difference (complete minus retained input), 95% bootstrap CI")
    ax.set_ylabel("Retained sequences")
    ax.set_title("Paired sequence removal across 250 patients", loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    with path.open("xb") as out:
        fig.savefig(out, format="png", dpi=160, metadata={"Software": "Matplotlib"})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    draw(parser.parse_args().output)
