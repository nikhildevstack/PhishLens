import pandas as pd
import pytest

from phishlens.data.splitting import extract_domain_group, split_dataset


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://example.com", "example.com"),
        ("https://www.example.com", "example.com"),
        ("https://shop.example.com", "example.com"),
        ("https://a.b.example.com/login", "example.com"),
        ("https://shop.example.co.uk", "example.co.uk"),
        ("https://login.example.co.za", "example.co.za"),
        ("https://EXAMPLE.COM", "example.com"),
        ("https://example.com.", "example.com"),
        ("https://example.com:8080/login", "example.com"),
        ("https://user@example.com/account", "example.com"),
    ],
)
def test_extract_domain_group(url: str, expected: str) -> None:
    """Check registered domain extraction."""
    assert extract_domain_group(url) == expected


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://project.github.io", "project.github.io"),
        ("https://login.project.github.io", "project.github.io"),
        ("https://blog.blogspot.com", "blog.blogspot.com"),
        ("https://shop.blog.blogspot.com", "blog.blogspot.com"),
    ],
)
def test_extract_domain_group_private_suffix(url: str, expected: str) -> None:
    """Check grouping for privately operated suffixes."""
    assert extract_domain_group(url) == expected


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("http://192.0.2.1", "192.0.2.1"),
        ("http://192.0.2.1/login", "192.0.2.1"),
        ("https://[2001:db8::1]", "2001:db8::1"),
        ("https://[::1]/account", "::1"),
    ],
)
def test_extract_domain_group_ip_address(url: str, expected: str) -> None:
    """Check that IP addresses are grouped independently."""
    assert extract_domain_group(url) == expected


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("http://localhost", "localhost"),
        ("https://example.invalid", "example.invalid"),
        ("https://shop.example.invalid", "shop.example.invalid"),
    ],
)
def test_extract_domain_group_fallback(url: str, expected: str) -> None:
    """Check hostname fallback for unrecognised suffixes."""
    assert extract_domain_group(url) == expected


@pytest.mark.parametrize(
    "url",
    [
        "",
        "   ",
        "example.com",
        "https://",
        "http:///login",
        "ftp://example.com",
    ],
)
def test_extract_domain_group_invalid_url(url: str) -> None:
    """Check that invalid URLs are rejected."""
    with pytest.raises(ValueError):
        extract_domain_group(url)


def test_related_urls_share_domain_group() -> None:
    """Check that related URLs belong to the same group."""
    urls = [
        "https://example.com",
        "https://shop.example.com/products",
        "https://account.example.com/login",
        "http://www.example.com/contact",
    ]

    groups = {extract_domain_group(url) for url in urls}

    assert groups == {"example.com"}


def test_unrelated_urls_have_different_groups() -> None:
    """Check that unrelated domains remain separate."""
    first = extract_domain_group("https://example.com")
    second = extract_domain_group("https://example.org")

    assert first != second


@pytest.fixture
def sample_dataset() -> pd.DataFrame:
    """Create a synthetic dataset containing related URLs."""
    records = []

    for i in range(100):
        records.append(
            {
                "URL": f"https://example{i}.com",
                "label": i % 2,
            }
        )

        records.append(
            {
                "URL": f"https://shop.example{i}.com/login",
                "label": i % 2,
            }
        )

    return pd.DataFrame(records)


def test_split_dataset_returns_three_partitions(
    sample_dataset: pd.DataFrame,
) -> None:
    """Check that three non-empty DataFrames are returned."""
    partitions = split_dataset(sample_dataset)

    assert len(partitions) == 3

    for partition in partitions:
        assert isinstance(partition, pd.DataFrame)
        assert not partition.empty


def test_split_dataset_preserves_records(
    sample_dataset: pd.DataFrame,
) -> None:
    """Check that every original record appears exactly once."""
    train, validation, test = split_dataset(sample_dataset)

    combined = pd.concat(
        [train, validation, test],
        ignore_index=True,
    )

    expected = sample_dataset.sort_values("URL").reset_index(drop=True)
    actual = combined.sort_values("URL").reset_index(drop=True)

    pd.testing.assert_frame_equal(actual, expected)


def test_split_dataset_no_domain_overlap(
    sample_dataset: pd.DataFrame,
) -> None:
    """Check that domain groups do not overlap between partitions."""
    train, validation, test = split_dataset(sample_dataset)

    train_groups = set(train["URL"].map(extract_domain_group))
    validation_groups = set(validation["URL"].map(extract_domain_group))
    test_groups = set(test["URL"].map(extract_domain_group))

    assert train_groups.isdisjoint(validation_groups)
    assert train_groups.isdisjoint(test_groups)
    assert validation_groups.isdisjoint(test_groups)


def test_split_dataset_reproducible(
    sample_dataset: pd.DataFrame,
) -> None:
    """Check that repeated splitting produces identical partitions."""
    first = split_dataset(sample_dataset)
    second = split_dataset(sample_dataset)

    for left, right in zip(first, second, strict=True):
        pd.testing.assert_frame_equal(left, right)


def test_split_dataset_preserves_original(
    sample_dataset: pd.DataFrame,
) -> None:
    """Check that splitting leaves the original dataset unchanged."""
    original = sample_dataset.copy(deep=True)

    split_dataset(sample_dataset)

    pd.testing.assert_frame_equal(sample_dataset, original)


def test_split_dataset_resets_indices(
    sample_dataset: pd.DataFrame,
) -> None:
    """Check that each partition has a consecutive index."""
    partitions = split_dataset(sample_dataset)

    for partition in partitions:
        assert partition.index.tolist() == list(range(len(partition)))


def test_split_dataset_preserves_columns(
    sample_dataset: pd.DataFrame,
) -> None:
    """Check that the original columns are preserved."""
    partitions = split_dataset(sample_dataset)

    for partition in partitions:
        assert partition.columns.tolist() == sample_dataset.columns.tolist()


def test_split_dataset_expected_sizes(
    sample_dataset: pd.DataFrame,
) -> None:
    """Check partition sizes for equally sized domain groups."""
    train, validation, test = split_dataset(sample_dataset)

    assert len(train) == 140
    assert len(validation) == 30
    assert len(test) == 30


def test_split_dataset_empty() -> None:
    """Check that an empty dataset is rejected."""
    df = pd.DataFrame(columns=["URL", "label"])

    with pytest.raises(ValueError):
        split_dataset(df)


@pytest.mark.parametrize("column", ["URL", "label"])
def test_split_dataset_missing_column(
    sample_dataset: pd.DataFrame,
    column: str,
) -> None:
    """Check that missing required columns are rejected."""
    df = sample_dataset.drop(columns=[column])

    with pytest.raises(ValueError):
        split_dataset(df)


def test_split_dataset_mixed_label_domains(
    sample_dataset: pd.DataFrame,
) -> None:
    """Check that related URLs with different labels remain together."""
    df = sample_dataset.copy()

    df.loc[0, "label"] = 0
    df.loc[1, "label"] = 1

    partitions = split_dataset(df)

    containing_group = [
        partition
        for partition in partitions
        if "example0.com" in set(partition["URL"].map(extract_domain_group))
    ]

    assert len(containing_group) == 1

    group = containing_group[0]
    matching = group[group["URL"].map(extract_domain_group) == "example0.com"]

    assert len(matching) == 2
    assert set(matching["label"]) == {0, 1}
