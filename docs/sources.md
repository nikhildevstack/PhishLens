# Sources, attribution and licensing

This document records the upstream sources identified in the PhishLens benchmark. Dataset licences apply to the source datasets.
## 1. Dataset sources

| Source | Citation / location | Licence or terms recorded upstream | PhishLens use |
|---|---|---|---|
| PhiUSIIL | Prasad, A. & Chandra, S. (2024), *PhiUSIIL Phishing URL (Website)*, UCI Machine Learning Repository, dataset 967. https://doi.org/10.1016/j.cose.2023.103545 | CC BY 4.0 | Cleaned URL/label snapshot; use URL text and label only. |
| PhreshPhish | Dalton et al. (2025), *PhreshPhish: A Real-World, High-Quality, Large-Scale Phishing Website Dataset and Benchmark*. https://arxiv.org/abs/2507.10854. Dataset: https://huggingface.co/datasets/phreshphish/phreshphish | CC BY 4.0; dataset card says use only for anti-phishing research. | URL-only training and external test extracts. |
| StealthPhisher V2 | Jha et al. (2025), *StealthPhisher Phishing Attack Dataset*, Mendeley Data V2, DOI: 10.17632/m2479kmybx.2. https://data.mendeley.com/datasets/m2479kmybx/2 | CC BY 4.0 | URL and label fields only; page/interaction features are not used. |
| Kaitholikkal and Arthi | Kaitholikkal, J. K. S. & Arthi, B. (2024), *Phishing URL dataset*, Mendeley Data V1, DOI: 10.17632/vfszbj9b36.1. https://data.mendeley.com/datasets/vfszbj9b36/1 | CC BY 4.0 | URL and label fields only. |
| Wangchuk | Wangchuk, T. (2026), *Phishing URL dataset*, Mendeley Data V1, DOI: 10.17632/3jddhy2f6s.1. https://data.mendeley.com/datasets/3jddhy2f6s/1 | CC BY 4.0 | URL and label fields only; native label mapping is reversed in the PhishLens source adapter. |
| PhishTank verified feed | Developer information: https://phishtank.org/developer_info.php. Terms: https://phishtank.org/terms.php | - | Dated verified/online phishing feed snapshot used to construct `extra`, `tune` and `fresh` partitions. |


## 2. External references checked for this documentation revision

- UCI PhiUSIIL dataset page: https://archive.ics.uci.edu/dataset/967/phiusil%2Bphishing%2Burl%2Bdataset
- PhreshPhish dataset card: https://huggingface.co/datasets/phreshphish/phreshphish
- StealthPhisher Mendeley record: https://data.mendeley.com/datasets/m2479kmybx/2
- Kaitholikkal and Arthi Mendeley record: https://data.mendeley.com/datasets/vfszbj9b36/1
- Wangchuk Mendeley record: https://data.mendeley.com/datasets/3jddhy2f6s/1
- PhishTank developer information: https://phishtank.org/developer_info.php
- PhishTank terms: https://phishtank.org/terms.php
