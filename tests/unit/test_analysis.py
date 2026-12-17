import pandas as pd
import pytest

from phishlens.features.analysis import compare_features, count_feature_collisions


def test_count_feature_collisions() -> None:
    df = pd.DataFrame(
        {
            "URL": [
                "https://example.org/aa",
                "https://example.org/bb",
                "https://example.org/cc",
                "https://example.org/1",
                "https://example.org/2",
                "https://example.org",
            ],
            "label": [0, 0, 1, 0, 1, 1],
        },
        index=[4, 8, 12, 16, 20, 24],
    )
    original = df.copy()

    assert count_feature_collisions(df) == {
        "unique_urls": 6,
        "feature_combinations": 3,
        "conflicting_combinations": 2,
        "affected_urls": 5,
        "minimum_errors": 2,
    }
    pd.testing.assert_frame_equal(df, original)


@pytest.mark.parametrize("label", [0, 1])
def test_same_label_is_not_a_conflict(label: int) -> None:
    df = pd.DataFrame(
        {
            "URL": ["https://example.org/a", "https://example.org/b"],
            "label": [label, label],
        }
    )

    result = count_feature_collisions(df)

    assert result["feature_combinations"] == 1
    assert result["conflicting_combinations"] == 0
    assert result["affected_urls"] == 0
    assert result["minimum_errors"] == 0


def test_repeated_url_is_counted_once() -> None:
    df = pd.DataFrame(
        {
            "URL": [
                "https://example.org/a",
                "https://example.org/a",
                "https://example.org/b",
            ],
            "label": [0, 0, 1],
        }
    )

    result = count_feature_collisions(df)

    assert result["unique_urls"] == 2
    assert result["affected_urls"] == 2
    assert result["minimum_errors"] == 1


def test_conflicting_labels_for_one_url_are_rejected() -> None:
    df = pd.DataFrame({"URL": ["https://example.org"] * 2, "label": [0, 1]})

    with pytest.raises(ValueError, match="conflicting labels"):
        count_feature_collisions(df)


def test_compare_features_by_label() -> None:
    df = pd.DataFrame(
        {
            "URL": [
                "https://example.org",
                "http://example.org/a",
                "http://example.org/b",
                "https://example.org/c123?id=4",
            ],
            "label": [1, 0, 0, 0],
        },
        index=[5, 2, 9, 14],
    )
    original = df.copy()

    summary = compare_features(df)

    assert len(summary) == 15
    assert "label" not in summary.index
    assert summary["Phishing"].loc["digit_count", "Mean"] == pytest.approx(4 / 3)
    assert summary["Phishing"].loc["digit_count", "Median"] == 0
    assert summary["Phishing"].loc["query_length", "Non-zero"] == 1
    assert summary["Phishing"].loc["uses_https", "Non-zero (%)"] == pytest.approx(
        100 / 3
    )
    assert summary["Legitimate"].loc["uses_https", "Non-zero (%)"] == 100
    assert summary["Legitimate"].loc["path_length", "Non-zero"] == 0
    pd.testing.assert_frame_equal(df, original)


def test_compare_features_ignores_duplicate_urls() -> None:
    df = pd.DataFrame(
        {
            "URL": [
                "https://example.org",
                "http://example.org/a",
                "https://example.org/b",
            ],
            "label": [1, 0, 0],
        }
    )
    repeated = pd.concat([df, df.iloc[[1]]])

    pd.testing.assert_frame_equal(compare_features(df), compare_features(repeated))


@pytest.mark.parametrize("label", [0, 1])
def test_compare_features_requires_both_classes(label: int) -> None:
    df = pd.DataFrame({"URL": ["https://example.org"], "label": [label]})

    with pytest.raises(ValueError, match="Both phishing and legitimate"):
        compare_features(df)


def test_compare_features_rejects_conflicting_labels() -> None:
    df = pd.DataFrame({"URL": ["https://example.org"] * 2, "label": [0, 1]})

    with pytest.raises(ValueError, match="conflicting labels"):
        compare_features(df)
