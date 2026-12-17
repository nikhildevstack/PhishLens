from pathlib import Path

import pandas as pd

from phishlens.data.splitting import extract_domain_group, split_dataset

INPUT_PATH = Path("data/processed/phiusiil_cleaned.csv")
OUTPUT_DIR = Path("data/processed/splits")


def main() -> None:
    """Create and export domain-grouped dataset partitions."""
    df = pd.read_csv(INPUT_PATH)

    train, validation, test = split_dataset(df)

    partitions = {
        "train": train,
        "validation": validation,
        "test": test,
    }

    groups = {
        name: set(partition["URL"].map(extract_domain_group))
        for name, partition in partitions.items()
    }

    if (
        groups["train"] & groups["validation"]
        or groups["train"] & groups["test"]
        or groups["validation"] & groups["test"]
    ):
        raise ValueError("Domain overlap detected between partitions.")

    combined = pd.concat(partitions.values(), ignore_index=True)

    pd.testing.assert_frame_equal(
        df.sort_values("URL").reset_index(drop=True),
        combined.sort_values("URL").reset_index(drop=True),
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for name, partition in partitions.items():
        output_path = OUTPUT_DIR / f"{name}.csv"

        partition.to_csv(output_path, index=False, encoding="utf-8")

        print(f"{name}: {len(partition):,} records")
        print(f"Saved to {output_path}")


if __name__ == "__main__":
    main()
