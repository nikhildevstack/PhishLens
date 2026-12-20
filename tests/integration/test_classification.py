from pathlib import Path
from unittest.mock import Mock

import numpy as np
import pytest

from phishlens import __main__ as console
from phishlens.modeling.decision import save_threshold


def test_console(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    model_path = tmp_path / "model.joblib"
    model_path.write_bytes(b"model")
    threshold_path = tmp_path / "threshold.json"
    save_threshold(threshold_path, model_path, 0.5)
    model = Mock()
    model.component_scores.side_effect = [
        np.array([[2, 2, 2]]),
        ValueError("private input"),
        np.array([[0, 0, 0]]),
        np.array([[-2, -2, -2]]),
    ]
    monkeypatch.setattr(console.joblib, "load", lambda _: model)
    monkeypatch.setattr(
        "sys.argv",
        ["phishlens", "--model", str(model_path), "--threshold", str(threshold_path)],
    )
    inputs = iter(
        [
            "ftp://example.org",
            "https://example.org/a",
            "https://example.org/b",
            "https://example.org/c",
            "https://example.org/d",
            "",
        ]
    )
    monkeypatch.setattr(console, "getpass", lambda _: next(inputs))

    def block_connection(*args, **kwargs):
        pytest.fail("Network connection attempted")

    monkeypatch.setattr("socket.socket.connect", block_connection)
    monkeypatch.setattr("socket.getaddrinfo", block_connection)
    assert console.main() == 0
    output = capsys.readouterr().out
    for result in console.RESULTS.values():
        assert result in output
    assert output.count(console.WARNING) == 3
    assert "Invalid or unsupported URL" in output
    assert "Unable to complete assessment" in output
    assert "example.org" not in output
    assert "private input" not in output


def test_missing_model(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    monkeypatch.setattr("sys.argv", ["phishlens"])
    monkeypatch.chdir(tmp_path)
    assert console.main() == 1
    assert "No assessment made" in capsys.readouterr().out
