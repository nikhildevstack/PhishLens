import argparse
from pathlib import Path

import joblib
import pandas as pd

from phishlens.data.training import load_partition
from phishlens.modeling.decision import fixed_predictions, load_threshold
from phishlens.modeling.ensemble import combine_scores
from phishlens.modeling.evaluation import batch_predictions, evaluate_predictions

SPLITS = ("validation", "tune", "test", "external", "fresh")


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate a locally trained model.")
    parser.add_argument("data_dir", type=Path)
    parser.add_argument("--model", type=Path, default=Path("models/ensemble.joblib"))
    parser.add_argument("--threshold", type=Path)
    args = parser.parse_args()
    threshold = load_threshold(args.threshold, args.model) if args.threshold else None

    model = joblib.load(args.model)
    rows = []
    for split in SPLITS:
        frame = load_partition(args.data_dir / f"{split}.csv")
        scores = model.component_scores(frame["URL"].tolist())
        if threshold is not None:
            results = evaluate_predictions(
                frame["label"].to_numpy(),
                fixed_predictions(combine_scores(scores), threshold),
            )
            rows.append({"split": split, "model": "fixed", **results})
            continue
        for name, margins in (
            ("previous", scores[:, 0]),
            ("updated", combine_scores(scores)),
        ):
            results = evaluate_predictions(
                frame["label"].to_numpy(), batch_predictions(margins)
            )
            rows.append({"split": split, "model": name, **results})
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
