from pathlib import Path
from unittest.mock import Mock

import numpy as np
import pytest

from phishlens.modeling.decision import (
    classify_url,
    fixed_predictions,
    load_threshold,
    save_threshold,
    validation_threshold,
)


def test_validation_threshold() -> None:
    scores = np.arange(1000, dtype=float)
    threshold = validation_threshold(scores)
    assert threshold == 5
    assert (fixed_predictions(scores, threshold) == -1).sum() == 5


def test_fixed_predictions() -> None:
    scores = np.array([-2, -0.5, -0.4, 0, 0.4, 0.5, 2])
    assert fixed_predictions(scores, 0.5).tolist() == [1, 1, -1, -1, -1, 0, 0]


def test_single_prediction_matches_batch() -> None:
    scores = np.array([-2, -0.1, 0.3, 1])
    assert fixed_predictions(scores, 0.2).tolist() == [
        fixed_predictions(np.array([score]), 0.2)[0] for score in scores
    ]


@pytest.mark.parametrize("threshold", [-1, np.nan, np.inf])
def test_invalid_threshold(threshold: float) -> None:
    with pytest.raises(ValueError):
        fixed_predictions(np.array([0.1]), threshold)


@pytest.mark.parametrize("scores", [[], [np.nan], [np.inf], [[0.1]]])
def test_invalid_validation_scores(scores: list) -> None:
    with pytest.raises(ValueError):
        validation_threshold(np.array(scores))


def test_threshold_matches_model(tmp_path: Path) -> None:
    model = tmp_path / "model.joblib"
    model.write_bytes(b"model")
    path = tmp_path / "threshold.json"
    save_threshold(path, model, 0.25)
    assert load_threshold(path, model) == 0.25
    with pytest.raises(FileExistsError):
        save_threshold(path, model, 0.5)

    model.write_bytes(b"new model")
    with pytest.raises(ValueError, match="does not match"):
        load_threshold(path, model)


@pytest.mark.parametrize(
    "url",
    [
        "",
        "ftp://example.org",
        "https://",
        "https://example.org:99999",
        "https://example.org/" + "a" * 2048,
        "https://example.org/?token=private",
        "https://example.org/#section",
        "https://example.org/hello world",
    ],
)
def test_reject_unsupported_input(url: str) -> None:
    model = Mock()
    with pytest.raises(ValueError, match="invalid or outside"):
        classify_url(model, url, 0.5)
    model.component_scores.assert_not_called()


@pytest.mark.parametrize(("score", "expected"), [(-2, 1), (0, -1), (2, 0)])
def test_classify_url(score: float, expected: int) -> None:
    model = Mock()
    model.component_scores.return_value = np.array([[score, score, score]])
    url = "https://example.org/help"
    assert classify_url(model, url, 0.5) == expected
    model.component_scores.assert_called_once_with([url])
