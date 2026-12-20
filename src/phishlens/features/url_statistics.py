import re
from collections import Counter
from math import log2
from urllib.parse import urlsplit

import numpy as np

from phishlens.domains import DOMAIN_EXTRACTOR

KEYWORDS = (
    "login",
    "secure",
    "account",
    "bank",
    "verify",
    "auth",
    "update",
    "pay",
    "support",
    "mail",
    "office",
    "web",
    "sign",
    "index",
    "php",
    "html",
    "blog",
    "shop",
    "news",
    "service",
    "free",
    "cloud",
    "cdn",
    "app",
    "online",
    "bit",
    "help",
    "id",
    "www.",
)


def character_statistics(text: str) -> list[int | float]:
    """Measure the character distribution and runs in a URL component."""
    length = max(1, len(text))
    counts = Counter(text)
    digits = sum(char.isdigit() for char in text)
    vowels = sum(char in "aeiou" for char in text.lower())
    values = [
        len(counts),
        len(counts) / length,
        max(counts.values(), default=0),
        digits,
        digits / length,
        vowels,
        vowels / length,
        sum(char.isupper() for char in text),
        sum(char.islower() for char in text),
        -sum(count / length * log2(count / length) for count in counts.values()),
    ]
    values.extend(text.count(char) for char in "-._%/=&")
    for pattern in ("[a-zA-Z]+", "[0-9]+", "[bcdfghjklmnpqrstvwxyz]+"):
        runs = re.findall(pattern, text)
        values.extend([len(runs), max(map(len, runs), default=0)])
    return values


def extract_url_statistics(url: str) -> list[int | float]:
    """Extract the features used by the tree and neural classifiers."""
    parsed = urlsplit(url)
    hostname = parsed.hostname
    if not hostname or parsed.scheme not in ("http", "https"):
        raise ValueError("Invalid or unsupported URL")
    _ = parsed.port
    domain = DOMAIN_EXTRACTOR(hostname)
    tail = parsed.path + ("?" + parsed.query if parsed.query else "")
    values = [
        int(parsed.scheme == "https"),
        int(hostname.startswith("www.")),
        len(domain.suffix),
        domain.suffix.count("."),
        int(domain.is_private),
        len(parsed.query),
        len(parsed.path),
        len(url),
        hostname.count("."),
        len(hostname),
        len(domain.subdomain),
        domain.subdomain.count("."),
        len(domain.domain),
        int(hostname.endswith(".com")),
        int(hostname.endswith(".org")),
        int(hostname.endswith(".net")),
        int(hostname.endswith(".edu")),
        int(hostname.endswith(".gov")),
        int(parsed.path.endswith("/")),
        int(parsed.path == "/"),
        int("." in parsed.path.rsplit("/", 1)[-1]),
    ]
    for component in (domain.domain, domain.subdomain, tail):
        values.extend(character_statistics(component))
    values.extend(int(keyword in url.lower()) for keyword in KEYWORDS)
    return values


def feature_matrix(urls: list[str]) -> np.ndarray:
    return np.array([extract_url_statistics(url) for url in urls], dtype=np.float32)
