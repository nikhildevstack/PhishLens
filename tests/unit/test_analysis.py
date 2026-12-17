import pandas as pd
import pytest

from phishlens.features.analysis import count_feature_collisions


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
