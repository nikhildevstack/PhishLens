import csv
import io
from contextlib import contextmanager
from dataclasses import dataclass
from hashlib import file_digest
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

from phishlens.data.screening import screen_url

SEED = 42
CATEGORIES = ("bare", "slash", "deep", "query", "http")
QUOTAS = {
    0: (15_000, 25_000, 30_000, 10_000, 20_000),
    1: (20_000, 20_000, 40_000, 10_000, 10_000),
}
COLUMNS = ["URL", "label"]
SOURCE_COLUMNS = ["source", "record", "date", "kind"]
PARTITIONS = ("enriched", "validation", "test", "external", "extra", "tune", "fresh")
FEED_PARTITIONS = ("extra", "tune", "fresh")


@dataclass(frozen=True)
class Source:
    name: str
    filename: str
    url_column: str
    label_column: str
    labels: dict[str, int]
    member: str | None = None


SOURCES = (
    Source("external", "test-phresh.csv", "url", "label", {"phish": 0, "benign": 1}),
    Source("phresh", "train-phresh.csv", "url", "label", {"phish": 0, "benign": 1}),
    Source(
        "stealth",
        "stealthphisher.zip",
        "URL",
        "Label",
        {"Phishing": 0, "Legitimate": 1},
        "StealthPhisher Phishing Attack Dataset/StealthPhisher2025.csv",
    ),
    Source(
        "kaith",
        "phishing-url.zip",
        "url",
        "type",
        {"phishing": 0, "legitimate": 1},
        "Phishing URL dataset/URL dataset.csv",
    ),
    Source(
        "extra",
        "phishing-url.zip",
        "url",
        "Type",
        {"Phishing": 0},
        "Phishing URL dataset/Phishing URLs.csv",
    ),
    Source("wang", "3jdd.csv", "URL", "Label", {"1": 0, "0": 1}),
    Source("phi", "phiusiil_cleaned.csv", "URL", "label", {"0": 0, "1": 1}),
)


@contextmanager
def open_source(directory: Path, source: Source):
    path = directory / source.filename
    if source.member is None:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            yield stream
    else:
        with (
            ZipFile(path) as archive,
            archive.open(source.member) as binary,
            io.TextIOWrapper(binary, encoding="utf-8-sig", newline="") as stream,
        ):
            yield stream


def write_pool(directory: Path, path: Path) -> None:
    """Screen publisher records without altering the original URL strings."""
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(
            ["URL", "label", "source", "record", "date", "key", "domain", "kind"]
        )
        for source in SOURCES:
            count = 0
            with open_source(directory, source) as stream:
                for number, row in enumerate(csv.DictReader(stream), 1):
                    label = source.labels.get(row[source.label_column])
                    if label is None:
                        raise ValueError(
                            f"Unknown label in {source.name}, record {number}"
                        )
                    url = row[source.url_column]
                    info = screen_url(url)
                    if info is not None:
                        writer.writerow(
                            [
                                url,
                                label,
                                source.name,
                                number,
                                row.get("date", ""),
                                *info,
                            ]
                        )
                        count += 1
            print(f"{source.name}: {count:,} screened records", flush=True)


def remove_conflicts(pool: pd.DataFrame) -> pd.DataFrame:
    mixed = pool.groupby("key", sort=False)["label"].transform("nunique").gt(1)
    return pool.loc[~mixed].copy()


def grouped_split(
    frame: pd.DataFrame, size: float
) -> tuple[pd.DataFrame, pd.DataFrame]:
    splitter = GroupShuffleSplit(n_splits=1, test_size=size, random_state=SEED)
    left, right = next(splitter.split(frame, groups=frame["domain"]))
    return frame.iloc[left], frame.iloc[right]


def select_core(pool: pd.DataFrame) -> dict[str, pd.DataFrame]:
    reserved = set(pool.loc[pool["source"].eq("external"), "domain"])
    eligible = remove_conflicts(pool)
    external = eligible[eligible["source"].eq("external")].drop_duplicates("key")
    development = eligible[~eligible["domain"].isin(reserved)]
    development = development.sample(frac=1, random_state=SEED).drop_duplicates("key")
    development = development[development.groupby("domain", sort=False).cumcount() < 10]

    parts = []
    for label, quotas in QUOTAS.items():
        subset = development[development["label"].eq(label)]
        chosen = pd.concat(
            [
                subset[subset["kind"].eq(kind)].head(n)
                for kind, n in zip(CATEGORIES, quotas, strict=True)
            ]
        )
        parts.extend([chosen, subset.drop(chosen.index).head(100_000 - len(chosen))])
    balanced = pd.concat(parts).sample(frac=1, random_state=SEED)
    if balanced["label"].value_counts().to_dict() != {0: 100_000, 1: 100_000}:
        raise ValueError("Insufficient eligible records for the reference benchmark")

    train, remaining = grouped_split(balanced, 0.3)
    validation, test = grouped_split(remaining, 0.5)
    return {
        "train": train,
        "validation": validation,
        "test": test,
        "external": external,
    }


def expand_training(
    pool: pd.DataFrame, splits: dict[str, pd.DataFrame]
) -> pd.DataFrame:
    held = set(pool.loc[pool["source"].eq("external"), "domain"])
    held.update(splits["validation"]["domain"])
    held.update(splits["test"]["domain"])
    train = splits["train"]
    eligible = remove_conflicts(pool)
    additions = eligible[
        ~eligible["domain"].isin(held)
        & ~eligible["key"].isin(train["key"])
        & eligible["source"].eq("phresh")
    ].drop_duplicates("key")
    additions = additions.sample(frac=1, random_state=SEED)
    additions = additions[additions.groupby("domain").cumcount() < 15]
    return pd.concat([train, additions], ignore_index=True)


def split_feed(feed: pd.DataFrame, reserved: set[str]) -> dict[str, pd.DataFrame]:
    eligible = feed[feed["verified"].eq("yes") & feed["online"].eq("yes")].copy()
    eligible["info"] = eligible["url"].map(screen_url)
    eligible = eligible.dropna(subset=["info"]).copy()
    eligible["key"] = eligible["info"].str[0]
    eligible["domain"] = eligible["info"].str[1]
    eligible = eligible.sort_values("verification_time").drop_duplicates(
        "key", keep="last"
    )
    eligible = eligible[~eligible["domain"].isin(reserved)].copy()
    eligible["period"] = eligible["verification_time"].str.slice(0, 7)
    latest = eligible.groupby("domain")["period"].transform("max")
    masks = {
        "extra": latest < "2026-11",
        "tune": latest.eq("2026-11") & eligible["period"].eq("2026-11"),
        "fresh": eligible["period"].eq("2026-12"),
    }
    return {
        name: eligible[mask]
        .drop_duplicates("domain", keep="last")
        .rename(columns={"url": "URL"})
        .assign(label=0)[COLUMNS]
        for name, mask in masks.items()
    }


def validate_partitions(partitions: dict[str, pd.DataFrame]) -> None:
    domains = {}
    for name in PARTITIONS:
        frame = partitions[name]
        if frame.empty or not frame["label"].isin([0, 1]).all():
            raise ValueError(f"Invalid records in {name}")
        info = frame["URL"].map(screen_url)
        if info.isna().any() or not info.str[0].is_unique:
            raise ValueError(f"Invalid or duplicate URLs in {name}")
        groups = set(info.str[1])
        if name in FEED_PARTITIONS and (
            len(groups) != len(frame) or not frame["label"].eq(0).all()
        ):
            raise ValueError(f"Invalid feed partition: {name}")
        domains[name] = groups

    for left, right in combinations(domains, 2):
        if domains[left] & domains[right]:
            raise ValueError(f"Domain overlap between {left} and {right}")


def verify_hashes(directory: Path, hashes: dict[str, str]) -> None:
    for name, expected in hashes.items():
        with (directory / name).open("rb") as stream:
            actual = file_digest(stream, "sha256").hexdigest()
        if actual != expected:
            raise ValueError(f"SHA-256 mismatch: {name}")


def prepare_benchmark(sources: Path, output: Path, pool_path: Path) -> None:
    write_pool(sources, pool_path)
    pool = pd.read_csv(pool_path, keep_default_na=False)
    splits = select_core(pool)
    expanded = expand_training(pool, splits)
    reserved = set(expanded["domain"])
    for name in ("validation", "test", "external"):
        reserved.update(splits[name]["domain"])
    feed = pd.read_csv(sources / "verified_online.csv", keep_default_na=False)
    partitions = {**splits, "enriched": expanded, **split_feed(feed, reserved)}
    validate_partitions(partitions)
    for name, frame in partitions.items():
        frame[COLUMNS].to_csv(output / f"{name}.csv", index=False)
        print(f"{name}: {len(frame):,} URLs", flush=True)
    splits["train"][SOURCE_COLUMNS].to_csv(output / "train_sources.csv", index=False)
