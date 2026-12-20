import pytest

from phishlens.data.screening import screen_url


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://example.org", ("https://example.org/", "example.org", "bare")),
        ("https://EXAMPLE.org:443/", ("https://example.org/", "example.org", "slash")),
        (
            "https://shop.example.org/news",
            ("https://shop.example.org/news", "example.org", "deep"),
        ),
        ("http://example.org/news", ("http://example.org/news", "example.org", "http")),
        (
            "https://example.org/?page=2",
            ("https://example.org/?page=2", "example.org", "query"),
        ),
        (
            "https://a.example.co.uk/",
            ("https://a.example.co.uk/", "example.co.uk", "slash"),
        ),
        ("http://192.0.2.1/", ("http://192.0.2.1/", "192.0.2.1", "http")),
    ],
)
def test_screen_url(url, expected):
    assert screen_url(url) == expected


@pytest.mark.parametrize(
    "url",
    [
        "",
        "ftp://example.org/",
        "https://example.org/#section",
        "https://example.org/?token=abcd",
        "https://example.org/?%2574oken=abcd",
        "https://user@example.org/",
        "https://example.org:bad/",
        "https://example.org/a b",
        "https://example.org/\\path",
        "https://example.org/" + "a" * 2048,
        "https://example.invalid/",
        "https://example.org/0123456789",
    ],
)
def test_reject_url(url):
    assert screen_url(url) is None
