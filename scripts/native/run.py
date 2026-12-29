"""Offline checks from the public checkout. Never trains a model."""
import argparse
import os
import json
from replay_inputs import check
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def run(*args):
    subprocess.run([sys.executable, "-B", *args], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["verify", "statistics", "figures", "reproduce", "prepare"])
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    os.environ["MPLBACKEND"] = "Agg"
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    os.environ["PYTHONPATH"] = os.pathsep.join((str(ROOT), str(ROOT / "src")))
    plan = check(args.action)
    if args.action in ("verify", "reproduce"):
        run("scripts/check_release.py")
    if args.action == "verify":
        return
    if args.out:
        output = args.out.resolve()
        if output.is_relative_to(ROOT) and not output.is_relative_to(ROOT / "outputs"):
            parser.error("Choose a new folder outside the checkout or under outputs")
        output.mkdir(parents=True, exist_ok=False)
    else:
        output = Path(tempfile.mkdtemp(prefix="analysis-"))
    print(output, flush=True)
    if args.action == "prepare":
        (output / "replay.json").write_text(json.dumps(plan, indent=2), encoding="utf8")
        return
    if args.action in ("statistics", "reproduce"):
        run("scripts/check_case_selection.py")
        run("scripts/reproduce.py", "--output-root", output)
    if args.action in ("figures", "reproduce"):
        run("scripts/plot_removal.py", output / "sequence.png")


if __name__ == "__main__":
    main()
