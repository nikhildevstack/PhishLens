from pathlib import Path

import pandas as pd
import pytest

from phishlens.data.training import load_partition, training_partitions


@pytest.fixture
def partitions(tmp_path: Path) -> Path:
    original = pd.DataFrame(
        {"URL": ["https://example.org/", "https://example.com/"], "label": [0, 1]}
    )
    expanded = pd.concat(
        [
            original,
            pd.DataFrame({"URL": ["https://example.net/news"], "label": [1]}),
        ],
        ignore_index=True,
    )
    original.to_csv(tmp_path / "train.csv", index=False)
    expanded.to_csv(tmp_path / "enriched.csv", index=False)
    pd.DataFrame({"source": ["phi", "phresh"]}).to_csv(
        tmp_path / "train_sources.csv", index=False
    )
    pd.DataFrame({"URL": ["https://example.test/"], "label": [0]}).to_csv(
        tmp_path / "extra.csv", index=False
    )
    return tmp_path


def test_training_partitions(partitions: Path) -> None:
    original, expanded, specialist, feed = training_partitions(partitions)
    assert [len(x) for x in (original, expanded, specialist, feed)] == [2, 3, 3, 1]
    assert specialist["URL"].tolist() == [
        "https://example.com/",
        "https://example.net/news",
        "https://example.test/",
    ]


def test_source_count_mismatch(partitions: Path) -> None:
    pd.DataFrame({"source": ["phresh"]}).to_csv(
        partitions / "train_sources.csv", index=False
    )
    with pytest.raises(ValueError, match="do not match"):
        training_partitions(partitions)


def test_wrong_expansion_order(partitions: Path) -> None:
    path = partitions / "enriched.csv"
    frame = pd.read_csv(path)
    frame.iloc[::-1].to_csv(path, index=False)
    with pytest.raises(ValueError, match="do not match"):
        training_partitions(partitions)


def test_non_phishing_feed(partitions: Path) -> None:
    path = partitions / "extra.csv"
    frame = pd.read_csv(path).assign(label=1)
    frame.to_csv(path, index=False)
    with pytest.raises(ValueError, match="phishing records only"):
        training_partitions(partitions)


def test_duplicate_partition(tmp_path: Path) -> None:
    path = tmp_path / "train.csv"
    path.write_text("URL,label\nhttps://example.org,1\nhttps://example.org,1\n")
    with pytest.raises(ValueError, match="Duplicate URLs"):
        load_partition(path)
