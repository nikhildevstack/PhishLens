import numpy as np
import pytest

from phishlens.features.url_statistics import (
    character_statistics,
    extract_url_statistics,
    feature_matrix,
)


def test_character_statistics() -> None:
    values = character_statistics("a1a1")
    assert values[:10] == [2, 0.5, 2, 2, 0.5, 2, 0.5, 0, 2, 1]
    assert values[-6:] == [2, 1, 2, 1, 0, 0]


def test_empty_component() -> None:
    assert character_statistics("") == [0] * 23


def test_url_statistics() -> None:
    values = extract_url_statistics("https://www.example.org/a?b=1")
    assert len(values) == 119
    assert values[:21] == [
        1,
        1,
        3,
        0,
        0,
        3,
        2,
        29,
        2,
        15,
        3,
        0,
        7,
        0,
        1,
        0,
        0,
        0,
        0,
        0,
        0,
    ]
    assert values[-1] == 1


@pytest.mark.parametrize(
    "url", ["", "ftp://example.org", "http://", "https://example.org:bad"]
)
def test_invalid_url(url: str) -> None:
    with pytest.raises(ValueError):
        extract_url_statistics(url)


def test_feature_matrix() -> None:
    urls = ["https://example.org/", "https://example.org/news/123"]
    x = feature_matrix(urls)
    assert x.shape == (2, 119)
    assert x.dtype == np.float32
    assert np.isfinite(x).all()
    np.testing.assert_array_equal(
        x[0], np.array(extract_url_statistics(urls[0]), dtype=np.float32)
    )
