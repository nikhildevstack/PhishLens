from pathlib import Path

import pandas as pd

from phishlens.data.preprocessing import load_dataset, validate_dataset


def load_partition(path: Path) -> pd.DataFrame:
    frame = load_dataset(path)
    validate_dataset(frame)
    if not frame["URL"].is_unique:
        raise ValueError(f"Duplicate URLs in {path.name}")
    return frame


def training_partitions(directory: Path) -> tuple[pd.DataFrame, ...]:
    original = load_partition(directory / "train.csv")
    expanded = load_partition(directory / "enriched.csv")
    feed = load_partition(directory / "extra.csv")
    sources = pd.read_csv(directory / "train_sources.csv")

    if len(sources) != len(original) or not expanded.iloc[: len(original)].equals(
        original
    ):
        raise ValueError("Training data and source records do not match")
    if not feed["label"].eq(0).all():
        raise ValueError("The additional feed must contain phishing records only")

    specialist = pd.concat(
        [
            original[sources["source"].eq("phresh")],
            expanded.iloc[len(original) :],
            feed,
        ],
        ignore_index=True,
    )
    return original, expanded, specialist, feed
