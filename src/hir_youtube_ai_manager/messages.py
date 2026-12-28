"""Shared inter-agent message envelopes."""

from datetime import datetime, timezone


def agent_message(sender: str, recipient: str, run_id: str, kind: str, payload: dict) -> dict:
    sender = sender.strip()
    recipient = recipient.strip()
    run_id = run_id.strip()
    kind = kind.strip()
    if not all((sender, recipient, run_id, kind)):
        raise ValueError("sender, recipient, run_id, and kind are required")
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    return {
        "schema_version": 1,
        "message_id": f"{run_id}:{kind}:{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')}",
        "correlation_id": run_id,
        "sender": sender,
        "recipient": recipient,
        "kind": kind,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "payload": payload,
    }


def validate_message(message: dict) -> dict:
    required = {"schema_version", "message_id", "correlation_id", "sender", "recipient", "kind", "created_at", "payload"}
    missing = required - message.keys()
    if missing:
        raise ValueError(f"missing message fields: {', '.join(sorted(missing))}")
    if not isinstance(message["payload"], dict):
        raise ValueError("payload must be an object")
    return {"status": "valid", "correlation_id": message["correlation_id"]}
