import numpy as np


def batch_predictions(scores: np.ndarray) -> np.ndarray:
    """Apply the batch evaluation policy using the original CSV label mapping."""
    scores = np.asarray(scores)
    if scores.ndim != 1 or not len(scores) or not np.isfinite(scores).all():
        raise ValueError("Expected a non-empty array of finite scores")
    limit = min(999, len(scores) * 55 // 10_000)
    width = np.partition(np.abs(scores), limit)[limit]
    return np.where(np.abs(scores) < width, -1, np.where(scores > 0, 0, 1))


def evaluate_predictions(labels: np.ndarray, predictions: np.ndarray) -> dict:
    labels = np.asarray(labels)
    predictions = np.asarray(predictions)
    if labels.ndim != 1 or labels.shape != predictions.shape or not len(labels):
        raise ValueError("Labels and predictions must be matching non-empty arrays")
    if not np.isin(labels, [0, 1]).all() or not np.isin(predictions, [-1, 0, 1]).all():
        raise ValueError("Invalid label or prediction")

    phishing = labels == 0
    answered = predictions != -1
    return {
        "total": len(labels),
        "phishing": int(phishing.sum()),
        "false_alarms": int(((~phishing) & (predictions == 0)).sum()),
        "misses": int((phishing & (predictions == 1)).sum()),
        "caught": int((phishing & (predictions == 0)).sum()),
        "deferred": int((~answered).sum()),
        "phishing_deferred": int((phishing & ~answered).sum()),
        "coverage": float(answered.mean()),
        "accuracy_on_answered": (
            float((labels[answered] == predictions[answered]).mean())
            if answered.any()
            else None
        ),
    }
