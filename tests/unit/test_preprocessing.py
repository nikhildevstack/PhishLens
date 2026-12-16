from pathlib import Path

import pandas as pd
import pytest

from phishlens.data.preprocessing import (
    MAX_URL_LENGTH,
    clean_dataset,
    load_dataset,
    validate_dataset,
)


def test_load_dataset_selects_required_columns(tmp_path: Path) -> None:
    """Check that only the required columns are loaded."""
    path = tmp_path / "dataset.csv"

    path.write_text(
        "URL,label,extra\nhttps://example.com,1,100\nhttp://example.test,0,200\n",
        encoding="utf-8-sig",
    )

    df = load_dataset(path)

    assert df.shape == (2, 2)
    assert df.columns.tolist() == ["URL", "label"]
    assert df["label"].tolist() == [1, 0]
    assert df["URL"].tolist() == [
        "https://example.com",
        "http://example.test",
    ]


def test_load_dataset_missing_file(tmp_path: Path) -> None:
    """Check that a missing file raises FileNotFoundError."""
    path = tmp_path / "nonexistent.csv"

    with pytest.raises(FileNotFoundError):
        load_dataset(path)


def test_load_dataset_missing_column(tmp_path: Path) -> None:
    """Check that a missing required column raises ValueError."""
    path = tmp_path / "dataset.csv"

    path.write_text(
        "URL,extra\nhttps://example.com,100\nhttp://example.test,200\n",
        encoding="utf-8-sig",
    )

    with pytest.raises(ValueError):
        load_dataset(path)


def test_validate_dataset_valid() -> None:
    """Check that a valid dataset passes validation."""
    df = pd.DataFrame(
        {
            "URL": ["https://example.com", "http://example.test"],
            "label": [1, 0],
        }
    )

    original = df.copy(deep=True)

    assert validate_dataset(df) is None
    pd.testing.assert_frame_equal(df, original)


def test_validate_dataset_empty() -> None:
    """Check that an empty dataset raises ValueError."""
    df = pd.DataFrame(columns=["URL", "label"])

    with pytest.raises(ValueError, match="empty"):
        validate_dataset(df)


@pytest.mark.parametrize("column", ["URL", "label"])
def test_validate_dataset_missing_column(column: str) -> None:
    """Check that missing required columns raise ValueError."""
    data = {
        "URL": ["https://example.com"],
        "label": [1],
    }

    del data[column]
    df = pd.DataFrame(data)

    with pytest.raises(ValueError, match="missing required columns"):
        validate_dataset(df)


@pytest.mark.parametrize("column", ["URL", "label"])
def test_validate_dataset_missing_value(column: str) -> None:
    """Check that missing values raise ValueError."""
    df = pd.DataFrame(
        {
            "URL": ["https://example.com"],
            "label": [1],
        }
    )

    df.loc[0, column] = None

    with pytest.raises(ValueError, match="missing values"):
        validate_dataset(df)


@pytest.mark.parametrize("url", ["", " ", "   ", "\t", "\n"])
def test_validate_dataset_empty_url(url: str) -> None:
    """Check that empty or whitespace-only URLs are rejected."""
    df = pd.DataFrame(
        {
            "URL": [url],
            "label": [1],
        }
    )

    with pytest.raises(ValueError, match="empty or whitespace-only URLs"):
        validate_dataset(df)


@pytest.mark.parametrize("label", [-1, 2, 10, "invalid", 0.5])
def test_validate_dataset_invalid_label(label: object) -> None:
    """Check that invalid labels are rejected."""
    df = pd.DataFrame(
        {
            "URL": ["https://example.com"],
            "label": [label],
        }
    )

    with pytest.raises(ValueError, match="invalid labels"):
        validate_dataset(df)


def test_validate_dataset_conflicting_labels() -> None:
    """Check that identical URLs with different labels are rejected."""
    df = pd.DataFrame(
        {
            "URL": [
                "https://example.com",
                "https://example.com",
            ],
            "label": [1, 0],
        }
    )

    with pytest.raises(ValueError, match="conflicting labels"):
        validate_dataset(df)


def test_validate_dataset_consistent_duplicates() -> None:
    """Check that duplicate URLs with identical labels are accepted."""
    df = pd.DataFrame(
        {
            "URL": [
                "https://example.com",
                "https://example.com",
                "http://example.test",
            ],
            "label": [1, 1, 0],
        }
    )

    original = df.copy(deep=True)

    assert validate_dataset(df) is None
    pd.testing.assert_frame_equal(df, original)


def test_clean_dataset_removes_duplicates() -> None:
    """Check that duplicate URLs are removed, keeping the first occurrence."""
    df = pd.DataFrame(
        {
            "URL": [
                "https://example.com",
                "https://example.org",
                "https://example.com",
            ],
            "label": [1, 0, 1],
        }
    )

    cleaned = clean_dataset(df)

    assert len(cleaned) == 2
    assert cleaned["URL"].is_unique
    assert cleaned["URL"].tolist() == [
        "https://example.com",
        "https://example.org",
    ]


@pytest.mark.parametrize(
    ("length", "expected_rows"),
    [
        (MAX_URL_LENGTH - 1, 1),
        (MAX_URL_LENGTH, 1),
        (MAX_URL_LENGTH + 1, 0),
    ],
)
def test_clean_dataset_url_length(length: int, expected_rows: int) -> None:
    """Check that URLs exceeding the maximum length are removed."""
    prefix = "https://example.com/"
    url = prefix + "a" * (length - len(prefix))

    df = pd.DataFrame(
        {
            "URL": [url],
            "label": [1],
        }
    )

    cleaned = clean_dataset(df)

    assert len(cleaned) == expected_rows


def test_clean_dataset_resets_index() -> None:
    """Check that the cleaned DataFrame has a consecutive index."""
    df = pd.DataFrame(
        {
            "URL": [
                "https://example.com",
                "https://example.org",
                "https://example.net",
            ],
            "label": [1, 0, 1],
        },
        index=[10, 20, 30],
    )

    cleaned = clean_dataset(df)

    assert cleaned.index.tolist() == [0, 1, 2]


def test_clean_dataset_preserves_original() -> None:
    """Check that cleaning does not modify the original DataFrame."""
    df = pd.DataFrame(
        {
            "URL": [
                "https://example.com",
                "https://example.org",
                "https://example.com",
            ],
            "label": [1, 0, 1],
        }
    )

    original = df.copy(deep=True)

    cleaned = clean_dataset(df)

    pd.testing.assert_frame_equal(df, original)

    assert len(cleaned) == 2


def test_clean_dataset_idempotent() -> None:
    """Check that cleaning an already cleaned dataset changes nothing."""
    prefix = "https://example.com/"
    long_url = prefix + "a" * (MAX_URL_LENGTH + 1 - len(prefix))

    df = pd.DataFrame(
        {
            "URL": [
                "https://example.com",
                "https://example.com",
                long_url,
            ],
            "label": [1, 1, 0],
        }
    )

    first_clean = clean_dataset(df)
    second_clean = clean_dataset(first_clean)

    pd.testing.assert_frame_equal(first_clean, second_clean)


def test_clean_dataset_rejects_conflicting_labels() -> None:
    """Check that conflicting labels are rejected before duplicate removal."""
    df = pd.DataFrame(
        {
            "URL": [
                "https://example.com",
                "https://example.com",
            ],
            "label": [1, 0],
        }
    )

    with pytest.raises(ValueError, match="conflicting labels"):
        clean_dataset(df)
