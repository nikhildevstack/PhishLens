from ipaddress import ip_address
from urllib.parse import parse_qsl, urlsplit

import tldextract

_DOMAIN_EXTRACTOR = tldextract.TLDExtract(
    suffix_list_urls=(),
    include_psl_private_domains=True,
)


def extract_character_features(url: str) -> dict[str, int | float]:
    """Extract character-based features from a URL."""

    if not url.strip():
        raise ValueError("URL cannot be empty or whitespace-only")

    url_length = len(url)
    digit_count = sum(char.isdigit() for char in url)

    return {
        "url_length": url_length,
        "digit_count": digit_count,
        "digit_ratio": digit_count / url_length,
        "hyphen_count": url.count("-"),
        "dot_count": url.count("."),
        "at_count": url.count("@"),
        "percent_count": url.count("%"),
    }


def extract_structural_features(url: str) -> dict[str, int]:
    """Extract structural features from a URL."""

    if not url.strip():
        raise ValueError("URL cannot be empty or whitespace-only")

    try:
        parsed = urlsplit(url)

        if parsed.scheme.lower() not in ("http", "https"):
            raise ValueError("Unsupported URL scheme")

        hostname = parsed.hostname

        if not hostname:
            raise ValueError("URL must contain a hostname")

        _ = parsed.port

    except ValueError:
        raise ValueError("Invalid or unsupported URL") from None

    hostname_length = len(hostname)

    path_length = len(parsed.path)

    query_length = len(parsed.query)

    path_depth = len([segment for segment in parsed.path.split("/") if segment])

    query_parameters = parse_qsl(parsed.query, keep_blank_values=True)
    query_parameter_count = len(query_parameters)

    uses_https = int(parsed.scheme.lower() == "https")

    try:
        ip_address(hostname)
        has_ip_address = 1
    except ValueError:
        has_ip_address = 0

    return {
        "hostname_length": hostname_length,
        "path_length": path_length,
        "query_length": query_length,
        "path_depth": path_depth,
        "query_parameter_count": query_parameter_count,
        "uses_https": uses_https,
        "has_ip_address": has_ip_address,
        "subdomain_count": count_subdomains(hostname),
    }


def count_subdomains(hostname: str) -> int:
    """Count the subdomains in a hostname."""

    if not hostname.strip():
        raise ValueError("Hostname cannot be empty or whitespace-only")

    try:
        ip_address(hostname)
        return 0
    except ValueError:
        pass

    result = _DOMAIN_EXTRACTOR(hostname)

    if not result.suffix:
        return 0

    if not result.subdomain:
        return 0

    return len([component for component in result.subdomain.split(".") if component])


def extract_features(url: str) -> dict[str, int | float]:
    """Extract all features from a URL."""

    character_features = extract_character_features(url)
    structural_features = extract_structural_features(url)

    return character_features | structural_features
