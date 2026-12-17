from ipaddress import ip_address
from urllib.parse import urlsplit

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

from phishlens.data.preprocessing import validate_dataset
from phishlens.domains import DOMAIN_EXTRACTOR

RANDOM_SEED = 42
TEMPORARY_SIZE = 0.30
TEST_FRACTION = 0.50


def extract_domain_group(url: str) -> str:
    """Return the domain group used for dataset splitting."""

    if not url or not url.strip():
        raise ValueError("URL cannot be empty")

    parsed = urlsplit(url.strip())

    if parsed.scheme.lower() not in {"http", "https"}:
        raise ValueError("Unsupported URL scheme")

    hostname = parsed.hostname

    if not hostname:
        raise ValueError("URL must contain a hostname")

    hostname = hostname.lower().rstrip(".")

    if not hostname:
        raise ValueError("URL must contain a hostname")

    try:
        return str(ip_address(hostname))
    except ValueError:
        pass

    result = DOMAIN_EXTRACTOR(hostname)

    if result.domain and result.suffix:
        return f"{result.domain}.{result.suffix}"

    return hostname


def split_dataset(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Split the dataset into training, validation and test partitions."""

    validate_dataset(df)

    groups = df["URL"].map(extract_domain_group)

    splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=TEMPORARY_SIZE,
        random_state=RANDOM_SEED,
    )

    train_idx, temp_idx = next(splitter.split(df, groups=groups))

    train = df.iloc[train_idx].copy()
    temp = df.iloc[temp_idx].copy()

    temp_groups = groups.iloc[temp_idx]

    splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=TEST_FRACTION,
        random_state=RANDOM_SEED,
    )

    val_idx, test_idx = next(splitter.split(temp, groups=temp_groups))

    validation = temp.iloc[val_idx].copy()
    testing = temp.iloc[test_idx].copy()

    train = train.reset_index(drop=True)
    validation = validation.reset_index(drop=True)
    testing = testing.reset_index(drop=True)

    return train, validation, testing
