# PhishLens evaluation report

**Evaluation date:** 20 December 2026
**Decision policy:** fixed threshold selected from validation data
**Model artefacts:** `models/ensemble.joblib` and `models/threshold.json`


## 1. Metric definitions

Phishing is the positive class (`0`). Legitimate is class `1`. Abstention is `-1`.

- **TP:** phishing URL predicted as phishing.
- **FP:** legitimate URL predicted as phishing (false alarm).
- **FN:** phishing URL predicted as legitimate (miss).
- **TN:** legitimate URL predicted as legitimate.
- **Deferred:** URL assigned `-1`.
- **Coverage:** `(TP + FP + TN + FN) / total`.
- **Answered accuracy:** `(TP + TN) / (TP + FP + TN + FN)`.
- **Precision:** `TP / (TP + FP)`.
- **Answered recall:** `TP / (TP + FN)`, excluding deferred phishing examples.
- **Overall phishing recall:** `TP / all phishing examples`; deferred phishing examples count as not detected.
- **F1 (answered):** harmonic mean of precision and answered recall.
- **False-positive rate (all legitimate):** `FP / all legitimate examples`. Deferred legitimate examples are not counted as false alarms.

Metrics are rounded to two decimal places. The counts are the primary record.

## 2. Fixed-threshold results

| Partition | Total | Phishing | Legitimate | TP | FP | TN | FN | Deferred | Coverage | Answered accuracy |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Validation | 30,042 | 15,047 | 14,995 | 14,520 | 374 | 14,536 | 447 | 165 | 99.45% | 97.25% |
| Internal test | 29,781 | 14,989 | 14,792 | 14,464 | 395 | 14,313 | 439 | 170 | 99.43% | 97.18% |
| External test | 139,650 | 66,347 | 73,303 | 62,100 | 2,622 | 69,883 | 3,565 | 1,480 | 98.94% | 95.52% |
| Fresh phishing sample | 1,450 | 1,450 | 0 | 1,367 | 0 | N/A | 64 | 19 | 98.69% | 95.53% |



## 3. Derived metrics

| Partition | Precision | Answered recall | Overall phishing recall | F1 (answered) | False-positive rate (all legitimate) |
|---|---:|---:|---:|---:|---:|
| Validation | 97.49% | 97.01% | 96.50% | 97.25% | 2.49% |
| Internal test | 97.34% | 97.05% | 96.50% | 97.20% | 2.67% |
| External test | 95.95% | 94.57% | 93.60% | 95.25% | 3.58% |
| Fresh phishing sample | Not estimated | 95.53% | 94.28% | Not estimated | Not measurable |

For validation, internal test and external test, the confusion counts include the abstention row/column shown below. Precision and F1 are calculated on answered predictions; overall phishing recall counts deferred phishing URLs as not detected.

## 4. Confusion counts including abstentions

### Validation

| Actual class | Predicted phishing | Predicted legitimate | Deferred | Total |
|---|---:|---:|---:|---:|
| Phishing | 14,520 | 447 | 80 | 15,047 |
| Legitimate | 374 | 14,536 | 85 | 14,995 |

### Internal test

| Actual class | Predicted phishing | Predicted legitimate | Deferred | Total |
|---|---:|---:|---:|---:|
| Phishing | 14,464 | 439 | 86 | 14,989 |
| Legitimate | 395 | 14,313 | 84 | 14,792 |

### External test

| Actual class | Predicted phishing | Predicted legitimate | Deferred | Total |
|---|---:|---:|---:|---:|
| Phishing | 62,100 | 3,565 | 682 | 66,347 |
| Legitimate | 2,622 | 69,883 | 798 | 73,303 |

### Fresh phishing sample

| Actual class | Predicted phishing | Predicted legitimate | Deferred | Total |
|---|---:|---:|---:|---:|
| Phishing | 1,367 | 64 | 19 | 1,450 |
| Legitimate | N/A | N/A | N/A | 0 |

## 5. Interpretation

- Validation and internal-test answered accuracy are approximately 97.2%.
- External-test answered accuracy is lower at 95.52%.
- External-test false-positive rate across all legitimate examples is 3.58%, and overall phishing recall is 93.60%.



## 7. Reproduction command

Use the fixed threshold file so the evaluation matches the single-URL CLI:

```bash
python scripts/evaluate_model.py data/processed/benchmark \
    --threshold models/threshold.json
```

