import argparse
from pathlib import Path

import joblib

from phishlens.data.training import training_partitions
from phishlens.modeling.ensemble import fit_ensemble


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the phishing ensemble.")
    parser.add_argument("data_dir", type=Path)
    parser.add_argument("--output", type=Path, default=Path("models/ensemble.joblib"))
    args = parser.parse_args()

    if args.output.exists():
        parser.error("Output file already exists.")
    partitions = training_partitions(args.data_dir)
    print("Training classifiers.", flush=True)
    model = fit_ensemble(*partitions)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as output:
        joblib.dump(model, output, compress=3)
    print(f"Model saved to {args.output}")


if __name__ == "__main__":
    main()
