"""Registry-aware skill execution adapter."""

from .routing import ProviderRouter
from .quota import record_usage
from .state_store import load_state, save_state


class SkillExecutor:
    def __init__(self, registry: dict, provider_config: dict, state_path: str | None = None):
        self.registry = registry
        self.router = ProviderRouter(provider_config)
        self.state_path = state_path

    def execute(self, skill_name: str, operation):
        skill = next((item for item in self.registry["skills"] if item["name"] == skill_name), None)
        if skill is None:
            return {"status": "invalid_skill", "provider": "manual_queue", "result": None}

        candidates = skill["providers"]
        provider_config = {
            skill["capability"]: [
                {"name": name, "kind": "registry", "enabled": True}
                for name in candidates
            ]
        }
        router = ProviderRouter(provider_config)

        def routed_operation(provider):
            if provider.name == "manual_queue":
                raise RuntimeError("manual_queue is not an executable provider")
            return operation(provider.name)

        result = router.route(skill["capability"], routed_operation)
        if result["status"] == "success" and self.state_path:
            state = load_state(self.state_path)
            providers = state.setdefault("providers", {})
            provider = providers.setdefault(result["provider"], {})
            providers[result["provider"]] = record_usage(provider)
            save_state(self.state_path, state)
        if result["status"] == "manual_queue":
            result["skill"] = skill_name
        return result

