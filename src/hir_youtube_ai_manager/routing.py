"""Capability-based provider routing with quota/error fallback."""

from dataclasses import dataclass
from time import monotonic


@dataclass
class Provider:
    name: str
    kind: str
    enabled: bool = True
    failures: int = 0
    open_until: float = 0.0


class ProviderRouter:
    def __init__(self, providers: dict[str, list[dict]], retry_seconds: float = 300):
        self.providers = {
            capability: [Provider(**provider) for provider in entries]
            for capability, entries in providers.items()
        }
        self.retry_seconds = retry_seconds

    def route(self, capability: str, operation):
        candidates = self.providers.get(capability, [])
        now = monotonic()
        last_error = None
        for provider in candidates:
            if not provider.enabled:
                continue
            if provider.open_until > now:
                continue
            try:
                result = operation(provider)
                provider.failures = 0
                return {"provider": provider.name, "result": result, "status": "success"}
            except Exception as exc:
                last_error = exc
                provider.failures += 1
                if provider.failures >= 3:
                    provider.open_until = monotonic() + self.retry_seconds
        return {
            "provider": "manual_queue",
            "result": None,
            "status": "manual_queue",
            "error": str(last_error) if last_error else "no enabled provider",
        }

