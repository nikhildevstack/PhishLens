import re
from functools import lru_cache
from ipaddress import ip_address
from urllib.parse import unquote, urlsplit

from phishlens.data.preprocessing import MAX_URL_LENGTH
from phishlens.domains import DOMAIN_EXTRACTOR

SENSITIVE_TEXT = re.compile(
    r"@|[?&](?:[^&=]*(?:token|secret|password|session|email|api.key|signature|phone)"
    r"|key|sid|auth|sig|code|sso|uid|user)=|reset[-_/]?password"
    r"|[a-zA-Z0-9_-]{40}|\d{10}",
    re.IGNORECASE,
)


@lru_cache(maxsize=400_000)
def domain_group(hostname: str) -> str | None:
    try:
        return str(ip_address(hostname))
    except ValueError:
        domain = DOMAIN_EXTRACTOR(hostname)
        if domain.domain and domain.suffix:
            return f"{domain.domain}.{domain.suffix}"
        return None


def screen_url(url: str) -> tuple[str, str, str] | None:
    """Return a comparison key, domain group and URL category for eligible URLs."""
    if (
        not url.isascii()
        or len(url) > MAX_URL_LENGTH
        or re.search(r"[\x00-\x20\x7f\\]", url)
        or SENSITIVE_TEXT.search(unquote(unquote(url)))
    ):
        return None

    try:
        parsed = urlsplit(url)
        hostname = parsed.hostname
        if (
            not hostname
            or parsed.scheme not in ("http", "https")
            or parsed.username is not None
            or parsed.fragment
        ):
            return None
        hostname = hostname.rstrip(".")
        if (
            not re.fullmatch(r"[a-z0-9.-]+", hostname)
            or ".." in hostname
            or hostname.startswith(".")
            or any(
                len(part) > 63 or part.startswith("-") or part.endswith("-")
                for part in hostname.split(".")
            )
        ):
            return None
        port = parsed.port
        group = domain_group(hostname)
        if not group:
            return None

        default_port = 443 if parsed.scheme == "https" else 80
        authority = hostname
        if port and port != default_port:
            authority += f":{port}"
        key = f"{parsed.scheme}://{authority}{parsed.path or '/'}"
        if parsed.query:
            key += f"?{parsed.query}"
        if parsed.scheme == "http":
            category = "http"
        elif parsed.query:
            category = "query"
        elif not parsed.path:
            category = "bare"
        elif parsed.path == "/":
            category = "slash"
        else:
            category = "deep"
        return key, group, category
    except ValueError:
        return None
