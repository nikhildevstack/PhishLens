import hashlib
import json
from pathlib import Path

import numpy as np

from phishlens.data.screening import screen_url
from phishlens.modeling.ensemble import PhishingEnsemble, combine_scores


def validation_threshold(scores: np.ndarray) -> float:
    """Select a fixed margin using the validation partition only."""
    scores = np.asarray(scores)
    if scores.ndim != 1 or not len(scores) or not np.isfinite(scores).all():
        raise ValueError("Expected non-empty finite validation scores")
    limit = min(999, len(scores) * 55 // 10_000)
    return float(np.partition(np.abs(scores), limit)[limit])


def fixed_predictions(scores: np.ndarray, threshold: float) -> np.ndarray:
    scores = np.asarray(scores)
    if scores.ndim != 1 or not np.isfinite(scores).all():
        raise ValueError("Expected finite scores")
    if not np.isfinite(threshold) or threshold < 0:
        raise ValueError("Invalid decision threshold")
    return np.where(
        (np.abs(scores) < threshold) | (scores == 0),
        -1,
        np.where(scores > 0, 0, 1),
    )


def file_sha256(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save_threshold(path: Path, model_path: Path, threshold: float) -> None:
    if not np.isfinite(threshold) or threshold < 0:
        raise ValueError("Invalid decision threshold")
    settings = {"model_sha256": file_sha256(model_path), "threshold": threshold}
    with path.open("x", encoding="utf-8") as stream:
        json.dump(settings, stream, indent=2, allow_nan=False)
        stream.write("\n")


def load_threshold(path: Path, model_path: Path) -> float:
    settings = json.loads(path.read_text(encoding="utf-8"))
    if settings["model_sha256"] != file_sha256(model_path):
        raise ValueError("Threshold does not match the trained model")
    threshold = settings["threshold"]
    if (
        type(threshold) not in (int, float)
        or not np.isfinite(threshold)
        or threshold < 0
    ):
        raise ValueError("Invalid decision threshold")
    return float(threshold)


def classify_url(model: PhishingEnsemble, url: str, threshold: float) -> int:
    """Classify one supported URL without changing its text."""
    if not isinstance(url, str) or screen_url(url) is None:
        raise ValueError("URL is invalid or outside the supported input format")
    scores = combine_scores(model.component_scores([url]))
    return int(fixed_predictions(scores, threshold)[0])
