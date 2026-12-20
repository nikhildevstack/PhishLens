import numpy as np
import pytest

from phishlens.modeling.ensemble import combine_scores, neural_vectors
from phishlens.modeling.evaluation import batch_predictions, evaluate_predictions


def test_combine_scores() -> None:
    scores = np.array([[1.0, 2.0, -3.0], [-1.0, 0.0, 0.0]])
    np.testing.assert_allclose(combine_scores(scores), [0.78, -0.72])


@pytest.mark.parametrize("size", [1, 182, 1450, 139650, 230000])
def test_batch_limit(size: int) -> None:
    scores = np.linspace(-0.5, 1.0, size)
    predictions = batch_predictions(scores)
    assert (predictions == -1).sum() <= min(999, size * 55 // 10_000)


def test_score_direction() -> None:
    np.testing.assert_array_equal(batch_predictions(np.array([0.8, -0.3])), [0, 1])


@pytest.mark.parametrize("scores", [[], [np.nan], [np.inf], [[1, 2]]])
def test_invalid_scores(scores) -> None:
    with pytest.raises(ValueError, match="finite scores"):
        batch_predictions(np.array(scores))


def test_evaluation_counts() -> None:
    labels = np.array([0, 0, 0, 1, 1, 1])
    predictions = np.array([0, 1, -1, 0, 1, -1])
    assert evaluate_predictions(labels, predictions) == {
        "total": 6,
        "phishing": 3,
        "false_alarms": 1,
        "misses": 1,
        "caught": 1,
        "deferred": 2,
        "phishing_deferred": 1,
        "coverage": pytest.approx(4 / 6),
        "accuracy_on_answered": 0.5,
    }


def test_all_deferred() -> None:
    result = evaluate_predictions(np.array([0, 1]), np.array([-1, -1]))
    assert result["coverage"] == 0
    assert result["accuracy_on_answered"] is None


@pytest.mark.parametrize(
    ("labels", "predictions"),
    [([0], [0, 1]), ([], []), ([2], [0]), ([0], [2])],
)
def test_invalid_predictions(labels, predictions) -> None:
    with pytest.raises(ValueError):
        evaluate_predictions(np.array(labels), np.array(predictions))


def test_neural_vectors_distinguish_paths() -> None:
    urls = ["https://example.org/login", "https://example.org/news"]
    x = neural_vectors(urls, np.zeros((2, 119)))
    assert x.shape == (2, 8192 + 119)
    assert (x[0] != x[1]).nnz > 0
