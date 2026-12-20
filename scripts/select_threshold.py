import argparse
from pathlib import Path

import joblib

from phishlens.data.training import load_partition
from phishlens.modeling.decision import (
    fixed_predictions,
    save_threshold,
    validation_threshold,
)
from phishlens.modeling.ensemble import combine_scores
from phishlens.modeling.evaluation import evaluate_predictions


def main() -> None:
    parser = argparse.ArgumentParser(description="Select a fixed decision threshold.")
    parser.add_argument("data_dir", type=Path)
    parser.add_argument("--model", type=Path, default=Path("models/ensemble.joblib"))
    parser.add_argument("--output", type=Path, default=Path("models/threshold.json"))
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Threshold file already exists")
    frame = load_partition(args.data_dir / "validation.csv")
    model = joblib.load(args.model)
    scores = combine_scores(model.component_scores(frame["URL"].tolist()))
    threshold = validation_threshold(scores)
    results = evaluate_predictions(
        frame["label"].to_numpy(), fixed_predictions(scores, threshold)
    )
    save_threshold(args.output, args.model, threshold)
    print(f"Validation coverage: {results['coverage']:.2%}")
    print(
        f"Validation accuracy on answered URLs: {results['accuracy_on_answered']:.2%}"
    )
    print(f"Threshold saved to {args.output}")


if __name__ == "__main__":
    main()
