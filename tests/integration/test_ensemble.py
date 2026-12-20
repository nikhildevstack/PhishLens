from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest

from phishlens.modeling.ensemble import combine_scores, fit_ensemble
from phishlens.modeling.evaluation import batch_predictions


@pytest.mark.filterwarnings("ignore::sklearn.exceptions.ConvergenceWarning")
@pytest.mark.filterwarnings("ignore:Got `batch_size`")
def test_fit_and_reload(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def block_connection(*args, **kwargs):
        pytest.fail("The classifier attempted a network connection")

    monkeypatch.setattr("socket.socket.connect", block_connection)
    monkeypatch.setattr("socket.getaddrinfo", block_connection)
    urls = [
        "https://example.org/news",
        "https://example.net/shop",
        "https://example.com/articles",
        "https://example.edu/docs",
        "https://a.example.test/login/123",
        "https://b.example.test/verify",
        "https://c.example.test/account",
        "https://d.example.test/update",
    ]
    original = pd.DataFrame({"URL": urls, "label": [1] * 4 + [0] * 4})
    feed = pd.DataFrame({"URL": ["https://e.example.test/login"], "label": [0]})
    model = fit_ensemble(original, original, original, feed)
    path = tmp_path / "model.joblib"
    joblib.dump(model, path)
    test_urls = ["https://example.org/help", "https://f.example.test/verify"]
    scores = model.component_scores(test_urls)
    assert scores.shape == (2, 3)
    assert np.isfinite(scores).all()
    np.testing.assert_array_equal(scores, joblib.load(path).component_scores(test_urls))
    assert set(batch_predictions(combine_scores(scores))) <= {0, 1}
