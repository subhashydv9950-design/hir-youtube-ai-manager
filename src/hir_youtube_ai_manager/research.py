"""Offline source-verification structures and checks."""

from urllib.parse import urlparse

TRUSTED_PRIMARY_HINTS = ("gov.", ".gov/", ".edu/", "who.int", "nasa.gov", "energy.gov")


def validate_source(source: dict) -> dict:
    required = {"title", "url", "publisher", "published", "claim_supported"}
    missing = required - source.keys()
    if missing:
        raise ValueError(f"missing source fields: {', '.join(sorted(missing))}")

    url = str(source["url"]).strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("source URL must be an absolute HTTP(S) URL")
    if not str(source["title"]).strip() or not str(source["publisher"]).strip():
        raise ValueError("title and publisher are required")

    lowered_url = url.lower()
    primary = any(hint in lowered_url for hint in TRUSTED_PRIMARY_HINTS)
    source_type = "primary_or_authoritative_hint" if primary else "secondary_or_unclassified"
    return {
        "title": source["title"].strip(),
        "url": url,
        "publisher": source["publisher"].strip(),
        "published": source["published"],
        "claim_supported": source["claim_supported"],
        "source_type": source_type,
        "verification": "pending_human_review",
    }


def verify_research(sources: list[dict]) -> dict:
    validated = [validate_source(source) for source in sources]
    has_primary = any(source["source_type"] == "primary_or_authoritative_hint" for source in validated)
    supported = all(bool(source["claim_supported"]) for source in validated)
    return {
        "sources": validated,
        "status": "ready_for_review" if has_primary and supported and validated else "blocked_needs_sources",
        "checks": {
            "has_authoritative_source": has_primary,
            "claims_have_source_support": supported,
            "human_verification": "required",
        },
    }

