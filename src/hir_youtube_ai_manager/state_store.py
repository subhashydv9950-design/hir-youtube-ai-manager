"""Atomic JSON state store for persistent provider and run state."""

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from datetime import datetime, timezone


def load_state(path: str) -> dict:
    file_path = Path(path)
    if not file_path.is_file():
        return {}
    try:
        state = json.loads(file_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        raise ValueError(f"invalid state file: {exc}") from exc
    if not isinstance(state, dict):
        raise ValueError("state root must be an object")
    return state


def save_state(path: str, state: dict) -> None:
    if not isinstance(state, dict):
        raise ValueError("state root must be an object")
    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    temp = NamedTemporaryFile(
        "w",
        encoding="utf-8",
        dir=file_path.parent,
        delete=False,
    )
    try:
        json.dump(state, temp, indent=2, ensure_ascii=False)
        temp.write("\n")
        temp.close()
        os.replace(temp.name, file_path)
    except Exception:
        temp.close()
        try:
            os.unlink(temp.name)
        except OSError:
            pass
        raise


def touch_state(path: str, provider: str | None = None) -> dict:
    state = load_state(path)
    state["updated_at"] = datetime.now(timezone.utc).isoformat()
    providers = state.setdefault("providers", {})
    if provider:
        providers.setdefault(provider, {})
        providers[provider]["last_seen"] = state["updated_at"]
    save_state(path, state)
    return state

