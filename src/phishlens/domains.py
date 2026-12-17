"""Shared offline domain extraction configuration."""

import tldextract

DOMAIN_EXTRACTOR = tldextract.TLDExtract(
    suffix_list_urls=(),
    include_psl_private_domains=True,
)
