import pandas as pd
from sklearn.metrics import confusion_matrix

from phishlens.data.preprocessing import validate_dataset
from phishlens.features.extraction import extract_structural_features


def flags_url(url: str) -> bool:
    """Flag HTTP URLs and URLs with a non-empty path or query."""
    features = extract_structural_features(url)
    return (
        features["uses_https"] == 0
        or features["path_length"] > 0
        or features["query_length"] > 0
    )


def evaluate_baseline(df: pd.DataFrame) -> dict[str, int | float | None]:
    """Evaluate the rule on distinct PhiUSIIL URLs, treating phishing as positive."""
    validate_dataset(df)
    urls = df.drop_duplicates(subset="URL")
    phishing = urls["label"].eq(0)

    if phishing.nunique() != 2:
        raise ValueError("Both phishing and legitimate URLs are required.")

    flagged = urls["URL"].map(flags_url)
    matrix = confusion_matrix(phishing, flagged, labels=[False, True])
    tn, fp, fn, tp = matrix.ravel().tolist()

    return {
        "true_positives": tp,
        "true_negatives": tn,
        "false_positives": fp,
        "false_negatives": fn,
        "accuracy": (tp + tn) / len(urls),
        "precision": tp / (tp + fp) if tp + fp else None,
        "recall": tp / (tp + fn),
        "f1": 2 * tp / (2 * tp + fp + fn),
        "false_positive_rate": fp / (fp + tn),
        "false_negative_rate": fn / (fn + tp),
    }
