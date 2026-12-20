import pandas as pd

from phishlens.data.preprocessing import validate_dataset
from phishlens.features.extraction import extract_features


def _labelled_features(df: pd.DataFrame) -> pd.DataFrame:
    validate_dataset(df)

    urls = df.drop_duplicates(subset="URL")
    features = pd.DataFrame.from_records(extract_features(url) for url in urls["URL"])
    features["label"] = urls["label"].to_numpy()
    return features


def count_feature_collisions(df: pd.DataFrame) -> dict[str, int]:
    """Count distinct URLs that share all extracted features across both labels."""
    features = _labelled_features(df)
    columns = features.columns.drop("label").tolist()

    counts = features.groupby(columns)["label"].value_counts().unstack(fill_value=0)
    counts = counts.reindex(columns=[0, 1], fill_value=0)
    conflicts = counts[(counts[0] > 0) & (counts[1] > 0)]

    return {
        "unique_urls": len(features),
        "feature_combinations": len(counts),
        "conflicting_combinations": len(conflicts),
        "affected_urls": int(conflicts.sum().sum()),
        "minimum_errors": int(conflicts.min(axis=1).sum()),
    }


def compare_features(df: pd.DataFrame) -> pd.DataFrame:
    """Compare feature values for phishing and legitimate URLs in PhiUSIIL."""
    features = _labelled_features(df)
    labels = features.pop("label")

    if labels.nunique() != 2:
        raise ValueError("Both phishing and legitimate URLs are required.")

    summaries = {}
    for label, name in [(0, "Phishing"), (1, "Legitimate")]:
        group = features[labels == label]
        present = group.gt(0).sum()
        summaries[name] = pd.DataFrame(
            {
                "Mean": group.mean(),
                "Median": group.median(),
                "Non-zero": present,
                "Non-zero (%)": 100 * present / len(group),
            }
        )

    return pd.concat(summaries, axis=1)
