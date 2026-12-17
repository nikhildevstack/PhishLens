import pandas as pd

from phishlens.data.preprocessing import validate_dataset
from phishlens.features.extraction import extract_features


def count_feature_collisions(df: pd.DataFrame) -> dict[str, int]:
    """Count distinct URLs that share all extracted features across both labels."""
    validate_dataset(df)

    urls = df.drop_duplicates(subset="URL")
    features = pd.DataFrame.from_records(extract_features(url) for url in urls["URL"])
    columns = features.columns.tolist()
    features["label"] = urls["label"].to_numpy()

    counts = features.groupby(columns)["label"].value_counts().unstack(fill_value=0)
    counts = counts.reindex(columns=[0, 1], fill_value=0)
    conflicts = counts[(counts[0] > 0) & (counts[1] > 0)]

    return {
        "unique_urls": len(urls),
        "feature_combinations": len(counts),
        "conflicting_combinations": len(conflicts),
        "affected_urls": int(conflicts.sum().sum()),
        "minimum_errors": int(conflicts.min(axis=1).sum()),
    }
