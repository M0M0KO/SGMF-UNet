"""Verify the two published case ranks without loading or exporting images."""
import csv
from pathlib import Path


def check():
    source = Path(__file__).resolve().parents[1] / "source_tables/SGMF_UNet_Full_Modality_Metrics.csv"
    with source.open(encoding="utf-8-sig", newline="") as stream:
        scores = sorted((float(r["dice"]), r["patient_id"]) for r in csv.DictReader(stream)
                        if r["model"] == "sgmf_unet" and r["modality_subset"] == "dwi+adc+flair")
    if len(scores) != 250 or len({patient for _, patient in scores}) != 250:
        raise ValueError("Expected 250 independent case identifiers")
    for rank, case in [(125, 225), (25, 23)]:
        score, patient = scores[rank]
        if patient != f"strokecase{case:04d}" or not scores[rank-1][0] < score < scores[rank+1][0]:
            raise ValueError(f"Case mismatch or ambiguous tie at rank {rank}")
    print("Figure 3: both zero-based Dice ranks verified")


if __name__ == "__main__":
    check()
