"""Registry-aware skill execution adapter."""

from .quota import record_usage
from .state_store import load_state, save_state
from .provider_selection import select_provider
from .provider_health import classify_error
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path


class SkillExecutor:
    def __init__(self, registry: dict, provider_config: dict, state_path: str | None = None):
        self.registry = registry
        self.state_path = state_path
        policy_path = Path.cwd() / "config" / "free_only_policy.json"
        if not policy_path.is_file():
            policy_path = Path(__file__).resolve().parents[2] / "config" / "free_only_policy.json"
        self.free_only_policy = json.loads(policy_path.read_text(encoding="utf-8")) if policy_path.is_file() else {}

    def _free_only_allowed(self, provider_name: str) -> bool:
        if not self.free_only_policy or self.free_only_policy.get("mode") != "free_only":
            return True
        provider = self.free_only_policy.get("providers", {}).get(provider_name)
        if provider is None:
            return provider_name not in {"openai"}
        cost = str(provider.get("cost", "")).lower()
        if "paid" in cost or "billing" in cost:
            return False
        if provider_name == "gemini" and provider.get("requires_free_tier_validation"):
            return bool(provider.get("enabled"))
        return bool(provider.get("enabled", True))

    def execute(self, skill_name: str, operation):
        skill = next((item for item in self.registry["skills"] if item["name"] == skill_name), None)
        if skill is None:
            return {"status": "invalid_skill", "provider": "manual_queue", "result": None}

        candidates = [name for name in skill["providers"] if self._free_only_allowed(name)]
        if not candidates:
            return {"status": "manual_queue", "provider": "manual_queue", "result": None, "skill": skill_name}
        state = load_state(self.state_path) if self.state_path else {}
        selection = select_provider(candidates, state)
        if selection["status"] == "manual_queue":
            return {"status": "manual_queue", "provider": "manual_queue", "result": None, "skill": skill_name}

        selected = selection["provider"]
        candidates_from_selected = candidates[candidates.index(selected):] if selected in candidates else [selected]
        last_error = None
        for provider_name in candidates_from_selected:
            provider_state = state.get("providers", {}).get(provider_name, {})
            if provider_name != "manual_queue":
                check = select_provider([provider_name], state)
                if check["status"] == "manual_queue":
                    continue
            try:
                result_value = operation(provider_name)
                result = {"status": "success", "provider": provider_name, "result": result_value}
                if self.state_path:
                    state = load_state(self.state_path)
                    providers = state.setdefault("providers", {})
                    provider = providers.setdefault(provider_name, {})
                    providers[provider_name] = record_usage(provider)
                    save_state(self.state_path, state)
                return result
            except Exception as exc:
                last_error = exc
                kind = classify_error(exc)
                if kind == "auth" or kind == "provider_error":
                    break
                if kind == "quota" and self.state_path:
                    state = load_state(self.state_path)
                    providers = state.setdefault("providers", {})
                    provider = providers.setdefault(provider_name, {})
                    provider["enabled"] = False
                    provider["cooldown_until"] = (
                        datetime.now(timezone.utc) + timedelta(minutes=15)
                    ).isoformat()
                    save_state(self.state_path, state)

        result = {
            "status": "manual_queue",
            "provider": "manual_queue",
            "result": None,
            "error": str(last_error) if last_error else "no available provider",
            "skill": skill_name,
        }
        if result["status"] == "manual_queue":
            result["skill"] = skill_name
        return result

