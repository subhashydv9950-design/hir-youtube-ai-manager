"""Offline analytics helpers; live API access belongs in a separately authorized adapter."""


def analyze_metrics(metrics: dict) -> dict:
    required = {"views", "watch_hours", "subscribers_gained", "impressions", "impressions_clicked"}
    missing = required - metrics.keys()
    if missing:
        raise ValueError(f"missing metrics: {', '.join(sorted(missing))}")

    impressions = int(metrics["impressions"])
    clicks = int(metrics["impressions_clicked"])
    ctr = (clicks / impressions) if impressions else 0.0
    actions = []
    if ctr < 0.04:
        actions.append("Test clearer title/thumbnail combinations; CTR is below 4%.")
    if int(metrics["views"]) and int(metrics["watch_hours"]) * 60 / int(metrics["views"]) < 30:
        actions.append("Review the first 30 seconds and pacing for audience retention.")
    if int(metrics["subscribers_gained"]) < 0:
        actions.append("Investigate negative subscriber movement and recent audience signals.")

    return {
        "ctr": round(ctr, 4),
        "recommendations": actions or ["Metrics are within starter heuristics; continue controlled experiments."],
        "status": "review_required",
    }

