import pandas as pd
import pytest

from phishlens.modeling.baseline import evaluate_baseline, flags_url


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://example.org", False),
        ("http://example.org", True),
        ("https://example.org/", True),
        ("https://example.org/products", True),
        ("https://example.org?id=1", True),
        ("https://example.org?", False),
        ("https://example.org#section", False),
    ],
)
def test_flags_url(url: str, expected: bool) -> None:
    assert flags_url(url) is expected


def test_evaluate_baseline() -> None:
    df = pd.DataFrame(
        {
            "URL": [
                "http://example.org",
                "https://example.org/a",
                "https://example.org/b",
                "https://example.org",
                "https://example.net",
                "https://example.com",
                "https://example.net/c",
                "https://example.net/d",
            ],
            "label": [0, 0, 0, 0, 1, 1, 1, 1],
        }
    )
    original = df.copy()

    assert evaluate_baseline(df) == {
        "true_positives": 3,
        "true_negatives": 2,
        "false_positives": 2,
        "false_negatives": 1,
        "accuracy": 5 / 8,
        "precision": 3 / 5,
        "recall": 3 / 4,
        "f1": 6 / 9,
        "false_positive_rate": 2 / 4,
        "false_negative_rate": 1 / 4,
    }
    pd.testing.assert_frame_equal(df, original)


def test_no_urls_flagged() -> None:
    df = pd.DataFrame(
        {"URL": ["https://example.org", "https://example.net"], "label": [0, 1]}
    )
    results = evaluate_baseline(df)

    assert results["precision"] is None
    assert results["recall"] == 0
    assert results["false_negative_rate"] == 1


def test_repeated_urls_are_counted_once() -> None:
    df = pd.DataFrame(
        {"URL": ["http://example.org", "https://example.net"], "label": [0, 1]}
    )
    assert evaluate_baseline(pd.concat([df, df])) == evaluate_baseline(df)


@pytest.mark.parametrize("label", [0, 1])
def test_baseline_requires_both_classes(label: int) -> None:
    df = pd.DataFrame({"URL": ["https://example.org"], "label": [label]})

    with pytest.raises(ValueError, match="Both phishing and legitimate"):
        evaluate_baseline(df)


def test_baseline_rejects_conflicting_labels() -> None:
    df = pd.DataFrame({"URL": ["https://example.org"] * 2, "label": [0, 1]})

    with pytest.raises(ValueError, match="conflicting labels"):
        evaluate_baseline(df)
