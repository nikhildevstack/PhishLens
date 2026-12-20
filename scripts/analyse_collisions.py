from pathlib import Path

from phishlens.data.preprocessing import load_dataset
from phishlens.features.analysis import count_feature_collisions

TRAINING_DATA = Path("data/processed/splits/train.csv")


def main() -> None:
    results = count_feature_collisions(load_dataset(TRAINING_DATA))

    print(f"Unique URLs: {results['unique_urls']:,}")
    print(f"Feature combinations: {results['feature_combinations']:,}")
    print(f"Conflicting combinations: {results['conflicting_combinations']:,}")
    print(f"Affected URLs: {results['affected_urls']:,}")
    print(f"Minimum errors: {results['minimum_errors']:,}")


if __name__ == "__main__":
    main()
