import argparse
from pathlib import Path

import joblib
import pandas as pd

from phishlens.data.training import load_partition
from phishlens.modeling.ensemble import combine_scores
from phishlens.modeling.evaluation import batch_predictions, evaluate_predictions

SPLITS = ("validation", "tune", "test", "external", "fresh")


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate a locally trained model.")
    parser.add_argument("data_dir", type=Path)
    parser.add_argument("--model", type=Path, default=Path("models/ensemble.joblib"))
    args = parser.parse_args()

    model = joblib.load(args.model)
    rows = []
    for split in SPLITS:
        frame = load_partition(args.data_dir / f"{split}.csv")
        scores = model.component_scores(frame["URL"].tolist())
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
