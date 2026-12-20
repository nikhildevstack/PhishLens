from hashlib import sha256
from pathlib import Path

import pandas as pd
import pytest

from phishlens.data.benchmark import (
    PARTITIONS,
    expand_training,
    grouped_split,
    remove_conflicts,
    split_feed,
    validate_partitions,
    verify_hashes,
)


def test_remove_conflicts():
    pool = pd.DataFrame({"key": ["a", "a", "b", "b"], "label": [0, 1, 1, 1]})
    result = remove_conflicts(pool)
    assert result["key"].tolist() == ["b", "b"]
    assert len(pool) == 4


def test_grouped_split():
    frame = pd.DataFrame({"domain": ["a", "a", "b", "b", "c", "c"]})
    left, right = grouped_split(frame, 0.5)
    assert set(left["domain"]).isdisjoint(right["domain"])
    assert len(left) + len(right) == len(frame)


def test_expand_training():
    pool = pd.DataFrame(
        {
            "URL": ["a", "b", "c", "d", "e", "f", "g"],
            "key": ["a", "b", "c", "d", "a", "f", "g"],
            "domain": ["a", "a", "c", "d", "a", "f", "g"],
            "label": [0, 1, 1, 1, 0, 0, 1],
            "source": [
                "phresh",
                "phresh",
                "external",
                "phresh",
                "phresh",
                "phresh",
                "phi",
            ],
        }
    )
    splits = {
        "train": pool.iloc[[0]],
        "validation": pool.iloc[[3]],
        "test": pool.iloc[[5]],
    }
    expanded = expand_training(pool, splits)
    assert expanded["URL"].tolist() == ["a", "b"]


def test_split_feed():
    feed = pd.DataFrame(
        [
            ("https://example.org/old", "yes", "yes", "2026-10-01"),
            ("https://example.org/new", "yes", "yes", "2026-12-01"),
            ("https://example.net/nov", "yes", "yes", "2026-11-02"),
            ("https://example.com/old", "yes", "yes", "2026-10-02"),
            ("https://example.com/latest", "yes", "yes", "2026-10-03"),
            ("https://example.edu/held", "yes", "yes", "2026-12-01"),
            ("https://example.gov/unknown", "no", "yes", "2026-12-01"),
            ("https://example.info/offline", "yes", "no", "2026-12-01"),
        ],
        columns=["url", "verified", "online", "verification_time"],
    )
    result = split_feed(feed, {"example.edu"})
    assert result["extra"]["URL"].tolist() == ["https://example.com/latest"]
    assert result["tune"]["URL"].tolist() == ["https://example.net/nov"]
    assert result["fresh"]["URL"].tolist() == ["https://example.org/new"]
    assert all(frame["label"].eq(0).all() for frame in result.values())


@pytest.fixture
def partitions():
    urls = [
        "https://example.org/",
        "https://example.net/",
        "https://example.com/",
        "https://example.edu/",
        "https://example.gov/",
        "https://example.info/",
        "https://example.co.uk/",
    ]
    return {
        name: pd.DataFrame({"URL": [url], "label": [0]})
        for name, url in zip(PARTITIONS, urls, strict=True)
    }


def test_disjoint_partitions(partitions):
    validate_partitions(partitions)


def test_domain_overlap_rejected(partitions):
    partitions["fresh"] = pd.DataFrame(
        {"URL": ["https://sub.example.org/"], "label": [0]}
    )
    with pytest.raises(ValueError, match="Domain overlap"):
        validate_partitions(partitions)


def test_duplicate_key_rejected(partitions):
    partitions["enriched"] = pd.DataFrame(
        {"URL": ["https://example.org", "https://example.org/"], "label": [0, 0]}
    )
    with pytest.raises(ValueError, match="duplicate"):
        validate_partitions(partitions)


def test_wrong_feed_label_rejected(partitions):
    partitions["extra"]["label"] = 1
    with pytest.raises(ValueError, match="Invalid feed partition"):
        validate_partitions(partitions)


def test_verify_hashes(tmp_path: Path):
    content = b"URL,label\nhttps://example.org,1\n"
    path = tmp_path / "train.csv"
    path.write_bytes(content)
    hashes = {"train.csv": sha256(content).hexdigest()}
    verify_hashes(tmp_path, hashes)
    path.write_bytes(b"changed")
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        verify_hashes(tmp_path, hashes)
