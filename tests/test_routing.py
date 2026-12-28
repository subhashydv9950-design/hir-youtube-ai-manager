from hir_youtube_ai_manager.routing import ProviderRouter


def test_routes_to_next_provider_after_error():
    router = ProviderRouter({
        "text": [
            {"name": "primary", "kind": "api", "enabled": True},
            {"name": "fallback", "kind": "local", "enabled": True},
        ]
    })

    def operation(provider):
        if provider.name == "primary":
            raise RuntimeError("quota")
        return "draft"

    routed = router.route("text", operation)
    assert routed["provider"] == "fallback"
    assert routed["result"] == "draft"


def test_manual_queue_when_all_fail():
    router = ProviderRouter({
        "text": [{"name": "only", "kind": "api", "enabled": True}]
    })
    routed = router.route("text", lambda provider: (_ for _ in ()).throw(RuntimeError("down")))
    assert routed["status"] == "manual_queue"

