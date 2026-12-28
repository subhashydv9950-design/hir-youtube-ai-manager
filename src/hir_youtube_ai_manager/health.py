"""Bounded workflow health decisions."""


def supervisor_decision(runs: list[dict]) -> dict:
    failures = [
        run for run in runs
        if run.get("conclusion") == "failure"
        and int(run.get("attempt", 1)) < 2
    ]
    blocked = [run for run in runs if run.get("conclusion") in {"cancelled", "timed_out"}]
    rerun_ids = [run["databaseId"] for run in failures if "databaseId" in run]
    alert = bool(blocked or len(failures) > 0)
    return {
        "rerun_ids": rerun_ids,
        "alert": alert,
        "failure_count": len(failures),
        "blocked_count": len(blocked),
        "status": "attention_required" if alert else "healthy",
    }

