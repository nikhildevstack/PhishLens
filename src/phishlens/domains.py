"""Shared offline domain extraction configuration."""

import tldextract

DOMAIN_EXTRACTOR = tldextract.TLDExtract(
    suffix_list_urls=(),
    cache_dir=None,
    include_psl_private_domains=True,
)
