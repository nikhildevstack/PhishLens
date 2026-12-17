import pytest

from phishlens.features.extraction import (
    count_subdomains,
    extract_character_features,
    extract_features,
    extract_structural_features,
)


def test_extract_character_features_valid_url() -> None:
    url = "https://example.com/123"

    features = extract_character_features(url)

    assert features["url_length"] == 23
    assert features["digit_count"] == 3
    assert features["digit_ratio"] == pytest.approx(3 / 23)
    assert features["hyphen_count"] == 0
    assert features["dot_count"] == 1
    assert features["at_count"] == 0
    assert features["percent_count"] == 0


@pytest.mark.parametrize("url", ["", " ", "   ", "\t", "\n"])
def test_extract_character_features_empty_url(url: str) -> None:
    with pytest.raises(ValueError):
        extract_character_features(url)


def test_extract_character_features_special_characters() -> None:
    url = "https://user@test-site.example.com/a%20b%21"

    features = extract_character_features(url)

    assert features["hyphen_count"] == 1
    assert features["dot_count"] == 2
    assert features["at_count"] == 1
    assert features["percent_count"] == 2
    assert features["digit_count"] == 4


def test_extract_character_features_no_digits() -> None:
    url = "https://example.com/home"

    features = extract_character_features(url)

    assert features["digit_count"] == 0
    assert features["digit_ratio"] == 0


def test_extract_character_features_digit_ratio() -> None:
    url = "https://example.com/123"

    features = extract_character_features(url)

    assert features["digit_ratio"] == pytest.approx(3 / 23)


def test_extract_character_features_keys() -> None:
    url = "https://example.com/123"

    features = extract_character_features(url)

    expected_keys = {
        "url_length",
        "digit_count",
        "digit_ratio",
        "hyphen_count",
        "dot_count",
        "at_count",
        "percent_count",
    }

    assert set(features.keys()) == expected_keys


def test_extract_structural_features_valid_url() -> None:
    """Check all structural features for a valid URL."""
    url = "https://shop.example.com/products/item?id=123&sort=asc"

    features = extract_structural_features(url)

    assert features == {
        "hostname_length": 16,
        "path_length": 14,
        "query_length": 15,
        "path_depth": 2,
        "query_parameter_count": 2,
        "uses_https": 1,
        "has_ip_address": 0,
        "subdomain_count": 1,
    }


@pytest.mark.parametrize(
    "url",
    [
        "",
        "   ",
        "example.com",
        "ftp://example.com",
        "https://",
        "http:///login",
        "https://example.com:99999",
        "https://example.com:abc",
    ],
)
def test_extract_structural_features_invalid_url(url: str) -> None:
    """Check that invalid and unsupported URLs are rejected."""
    with pytest.raises(ValueError):
        extract_structural_features(url)


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("http://192.0.2.1", 1),
        ("https://[2001:db8::1]", 1),
        ("https://example.com", 0),
        ("https://shop.example.com", 0),
    ],
)
def test_extract_structural_features_ip_address(url: str, expected: int) -> None:
    """Check IPv4 and IPv6 address detection."""
    features = extract_structural_features(url)

    assert features["has_ip_address"] == expected


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("", 0),
        ("/", 0),
        ("/login", 1),
        ("/products/item", 2),
        ("/a/b/c/", 3),
        ("/a//b///c/", 3),
    ],
)
def test_extract_structural_features_path_depth(path: str, expected: int) -> None:
    """Check that only non-empty path segments contribute to depth."""
    url = f"https://example.com{path}"

    features = extract_structural_features(url)

    assert features["path_depth"] == expected


@pytest.mark.parametrize(
    ("query", "expected"),
    [
        ("", 0),
        ("?id=1", 1),
        ("?id=1&page=2", 2),
        ("?id=1&page=2&category=", 3),
        ("?id=1&id=2", 2),
    ],
)
def test_extract_structural_features_query_parameters(
    query: str, expected: int
) -> None:
    """Check query parameter counts, including repeated and empty values."""
    url = f"https://example.com{query}"

    features = extract_structural_features(url)

    assert features["query_parameter_count"] == expected


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://example.com", 1),
        ("http://example.com", 0),
        ("HTTPS://example.com", 1),
    ],
)
def test_extract_structural_features_https(url: str, expected: int) -> None:
    """Check HTTPS detection"""
    features = extract_structural_features(url)

    assert features["uses_https"] == expected


def test_extract_structural_features_hostname() -> None:
    """Check that usernames and ports are excluded from hostname length."""
    url = "https://user@example.com:8080/login"

    features = extract_structural_features(url)

    assert features["hostname_length"] == 11


@pytest.mark.parametrize(
    ("hostname", "expected"),
    [
        ("example.com", 0),
        ("www.example.com", 1),
        ("shop.example.com", 1),
        ("account.shop.example.com", 2),
        ("a.b.c.example.com", 3),
        ("example.co.uk", 0),
        ("login.example.co.uk", 1),
        ("a.b.example.co.za", 2),
        ("example.com.", 0),
        ("www.example.com.", 1),
    ],
)
def test_count_subdomains(hostname: str, expected: int) -> None:
    """Check subdomain counts for common and multi-part suffixes."""
    assert count_subdomains(hostname) == expected


@pytest.mark.parametrize(
    "hostname",
    [
        "192.0.2.1",
        "127.0.0.1",
        "2001:db8::1",
        "::1",
    ],
)
def test_count_subdomains_ip_address(hostname: str) -> None:
    """Check that IP addresses have no subdomains."""
    assert count_subdomains(hostname) == 0


@pytest.mark.parametrize(
    ("hostname", "expected"),
    [
        ("project.github.io", 0),
        ("login.project.github.io", 1),
        ("blog.blogspot.com", 0),
        ("shop.blog.blogspot.com", 1),
    ],
)
def test_count_subdomains_private_suffix(hostname: str, expected: int) -> None:
    """Check subdomain counts for privately operated suffixes."""
    assert count_subdomains(hostname) == expected


@pytest.mark.parametrize(
    "hostname",
    ["", " ", "   ", "\t", "\n"],
)
def test_count_subdomains_empty_hostname(hostname: str) -> None:
    """Check that empty hostnames are rejected."""
    with pytest.raises(ValueError):
        count_subdomains(hostname)


@pytest.mark.parametrize(
    "hostname",
    [
        "localhost",
        "example.invalid",
        "shop.example.invalid",
    ],
)
def test_count_subdomains_unknown_suffix(hostname: str) -> None:
    """Check the fallback for unrecognised suffixes."""
    assert count_subdomains(hostname) == 0


def test_structural_features_include_subdomain_count() -> None:
    """Check that structural extraction includes subdomain count."""
    url = "https://account.shop.example.co.uk/login"

    features = extract_structural_features(url)

    assert features["subdomain_count"] == 2


def test_extract_features_expected_keys() -> None:
    """Check that all expected features are returned."""
    features = extract_features("https://example.com")

    expected_keys = {
        "url_length",
        "digit_count",
        "digit_ratio",
        "hyphen_count",
        "dot_count",
        "at_count",
        "percent_count",
        "hostname_length",
        "path_length",
        "query_length",
        "path_depth",
        "query_parameter_count",
        "uses_https",
        "has_ip_address",
        "subdomain_count",
    }

    assert set(features) == expected_keys
    assert len(features) == 15


def test_extract_features_combines_results() -> None:
    """Check that both feature groups are combined correctly."""
    url = "https://shop.example.com/products/123?id=456"

    character = extract_character_features(url)
    structural = extract_structural_features(url)

    features = extract_features(url)

    assert features == character | structural


def test_extract_features_numeric_values() -> None:
    """Check that every feature is numeric."""
    features = extract_features("https://example.com/123")

    assert all(type(value) in (int, float) for value in features.values())


def test_extract_features_deterministic() -> None:
    """Check that repeated extraction produces identical results."""
    url = "https://shop.example.com/login?id=123"

    first = extract_features(url)
    second = extract_features(url)

    assert first == second


@pytest.mark.parametrize(
    "url",
    [
        "",
        "   ",
        "example.com",
        "ftp://example.com",
        "https://",
        "https://example.com:99999",
    ],
)
def test_extract_features_invalid_url(url: str) -> None:
    """Check that invalid inputs are rejected."""
    with pytest.raises(ValueError):
        extract_features(url)


def test_extract_features_no_raw_url() -> None:
    """Check that the original URL is excluded from the features."""
    url = "https://example.com/private/account"

    features = extract_features(url)

    assert "url" not in features
    assert "URL" not in features
    assert url not in features.values()


def test_extract_features_consistent_order() -> None:
    """Check that feature ordering remains consistent across URLs."""
    first = extract_features("https://example.com")
    second = extract_features("http://192.0.2.1/login?id=123")

    assert list(first) == list(second)
