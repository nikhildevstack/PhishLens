from pathlib import Path

from phishlens.data.preprocessing import load_dataset
from phishlens.features.analysis import compare_features

TRAINING_DATA = Path("data/processed/splits/train.csv")


def main() -> None:
    df = load_dataset(TRAINING_DATA)
    summary = compare_features(df)

    print(summary.round(4).to_string())


if __name__ == "__main__":
    main()
