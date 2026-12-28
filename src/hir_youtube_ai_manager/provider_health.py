"""Typed provider error classification and health probe results."""


QUOTA_MARKERS = ("quota", "rate limit", "rate_limit", "too many requests", "429")
AUTH_MARKERS = ("unauthorized", "forbidden", "invalid token", "401", "403")
TRANSIENT_MARKERS = ("timeout", "timed out", "temporarily", "502", "503", "504")


def classify_error(error: Exception | str) -> str:
    text = str(error).lower()
    if any(marker in text for marker in QUOTA_MARKERS):
        return "quota"
    if any(marker in text for marker in AUTH_MARKERS):
        return "auth"
    if any(marker in text for marker in TRANSIENT_MARKERS):
        return "transient"
    return "provider_error"


def health_decision(provider: str, probe_error: Exception | str | None = None) -> dict:
    if probe_error is None:
        return {"provider": provider, "status": "healthy", "action": "use"}

    kind = classify_error(probe_error)
    action = {
        "quota": "cooldown",
        "auth": "manual_queue",
        "transient": "retry_then_fallback",
        "provider_error": "manual_queue",
    }[kind]
    return {
        "provider": provider,
        "status": "unhealthy",
        "error_kind": kind,
        "action": action,
    }


def probe_local_provider(provider: str) -> dict:
    if not provider.strip():
        raise ValueError("provider name is required")
    return {"provider": provider, "status": "healthy", "action": "use", "probe": "local"}


def apply_probe_snapshot(state: dict, probe: dict) -> dict:
    if not probe.get("provider"):
        raise ValueError("probe provider is required")
    updated = dict(state)
    providers = updated.setdefault("providers", {})
    provider = dict(providers.setdefault(probe["provider"], {}))
    provider["health_status"] = probe.get("status", "unknown")
    provider["health_action"] = probe.get("action")
    provider["probe"] = probe.get("probe")
    providers[probe["provider"]] = provider
    return updated


def credential_probe(secret_names: dict[str, bool]) -> dict:
    if not isinstance(secret_names, dict):
        raise ValueError("secret presence map is required")
    blocked = [name for name, present in secret_names.items() if not present]
    configured = [name for name, present in secret_names.items() if present]
    return {
        "status": "ready" if not blocked else "blocked",
        "configured": configured,
        "missing": blocked,
        "live_probe": "allowed" if not blocked else "blocked",
    }


def external_probe_request(provider: str, api_key: str | None, timeout: float = 10.0) -> dict:
    provider = provider.lower().strip()
    if provider not in {"openai", "gemini"}:
        raise ValueError("unsupported external provider")
    if not api_key:
        return {"provider": provider, "status": "blocked", "action": "manual_queue", "reason": "credential_missing"}

    import urllib.error
    import urllib.request

    if provider == "openai":
        request = urllib.request.Request(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {api_key}"},
        )
    else:
        request = urllib.request.Request(
            "https://generativelanguage.googleapis.com/v1beta/models",
            headers={"x-goog-api-key": api_key},
        )

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            response.read(1)
            return health_decision(provider)
    except urllib.error.HTTPError as exc:
        status = exc.code
        if status in (401, 403):
            kind = "auth"
        elif status == 429:
            kind = "quota"
        elif status >= 500:
            kind = "transient"
        else:
            kind = "provider_error"
        error_kind = kind
        if kind == "auth":
            return {"provider": provider, "status": "unhealthy", "error_kind": error_kind, "action": "manual_queue", "http_status": status}
        if kind == "quota":
            return {"provider": provider, "status": "unhealthy", "error_kind": error_kind, "action": "cooldown", "http_status": status}
        if kind == "transient":
            return {"provider": provider, "status": "unhealthy", "error_kind": error_kind, "action": "retry_then_fallback", "http_status": status}
        return {"provider": provider, "status": "unhealthy", "error_kind": error_kind, "action": "manual_queue", "http_status": status}
    except Exception as exc:
        kind = classify_error(exc)
        if kind == "auth":
            return {"provider": provider, "status": "unhealthy", "error_kind": kind, "action": "manual_queue"}
        if kind == "quota":
            return {"provider": provider, "status": "unhealthy", "error_kind": kind, "action": "cooldown"}
        if kind == "transient":
            return {"provider": provider, "status": "unhealthy", "error_kind": kind, "action": "retry_then_fallback"}
        return {"provider": provider, "status": "unhealthy", "error_kind": kind, "action": "manual_queue"}
