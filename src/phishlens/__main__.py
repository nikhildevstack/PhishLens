import argparse
import warnings
from getpass import GetPassWarning, getpass
from pathlib import Path
from pickle import UnpicklingError

import joblib

from phishlens.data.screening import screen_url
from phishlens.modeling.decision import classify_url, load_threshold

RESULTS = {
    0: "Potential phishing",
    1: "No phishing indicators detected",
    -1: "Unable to determine risk reliably",
}
WARNING = ""


def main() -> int:
    parser = argparse.ArgumentParser(description="Assess URLs offline.")
    parser.add_argument("--model", type=Path, default=Path("models/ensemble.joblib"))
    parser.add_argument("--threshold", type=Path, default=Path("models/threshold.json"))
    args = parser.parse_args()

    try:
        threshold = load_threshold(args.threshold, args.model)
        model = joblib.load(args.model)
    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        AttributeError,
        ImportError,
        EOFError,
        UnpicklingError,
    ):
        print("Unable to load the model or its decision threshold. No assessment made.")
        return 1

    print("PhishLens — offline URL assessment")
    print("Enter a URL or press Enter to exit. Input is hidden.")
    while True:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", GetPassWarning)
                url = getpass("URL > ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        except GetPassWarning:
            print("Hidden input unavailable. No assessment made.")
            return 1

        if not url:
            return 0
        if screen_url(url) is None:
            print("Invalid or unsupported URL. No assessment made.")
            continue
        try:
            result = classify_url(model, url, threshold)
            message = RESULTS[result]
        except (ValueError, RuntimeError, TypeError, AttributeError, KeyError):
            print("Unable to complete assessment.")
            continue
        print(message)
        print(WARNING)


if __name__ == "__main__":
    raise SystemExit(main())
