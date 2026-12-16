from pathlib import Path

import pandas as pd

MAX_URL_LENGTH = 2048


def load_dataset(path: Path) -> pd.DataFrame:
    """Load the URL and label columns from the source dataset."""
    df = pd.read_csv(path, encoding="utf-8-sig", usecols=["URL", "label"])

    return df


def validate_dataset(df: pd.DataFrame) -> None:
    """Validate the dataset before preprocessing."""

    if df.empty:
        raise ValueError("Dataset is empty.")

    required_columns = {"URL", "label"}

    if not required_columns.issubset(df.columns):
        raise ValueError("Dataset is missing required columns: URL and/or label.")

    if df[["URL", "label"]].isna().any().any():
        raise ValueError("Dataset contains missing values in URL or label.")

    if df["URL"].str.strip().eq("").any():
        raise ValueError("Dataset contains empty or whitespace-only URLs.")

    if not df["label"].isin([0, 1]).all():
        raise ValueError("Dataset contains invalid labels. Only 0 and 1 are allowed.")

    if (df.groupby("URL")["label"].nunique() > 1).any():
        raise ValueError("Dataset contains URLs with conflicting labels.")


def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicate and long URLs."""

    validate_dataset(df)

    cleaned = df.drop_duplicates(subset=["URL"], keep="first")

    cleaned = cleaned[cleaned["URL"].str.len() <= MAX_URL_LENGTH]

    cleaned = cleaned.reset_index(drop=True)

    return cleaned
