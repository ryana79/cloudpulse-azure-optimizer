from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any


def parse_date(value: str) -> date:
    cleaned = value
    if value.isdigit() and len(value) == 8:
        cleaned = f"{value[:4]}-{value[4:6]}-{value[6:]}"
    return datetime.fromisoformat(cleaned).date()


def align_demo_window(
    costs: list[dict[str, Any]],
    metrics: list[dict[str, Any]],
    *,
    today: date | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Shift frozen fixture timestamps so the newest cost day lands on today.

    Demo cost.json is a relative 20-day series. Summary KPIs and VM rules
    only look back 30 days, so January 2026 dates read as $0.00 / no signals
    when a recruiter opens the app later in the year.
    Inventory created-at stamps are left alone so stale-snapshot rules still fire.
    """
    if not costs:
        return costs, metrics

    anchor = today or date.today()
    newest = max(parse_date(item["date"]) for item in costs)
    offset = timedelta(days=(anchor - newest).days)
    if offset == timedelta(0):
        return costs, metrics

    shifted_costs = []
    for item in costs:
        updated = dict(item)
        updated["date"] = (parse_date(item["date"]) + offset).isoformat()
        shifted_costs.append(updated)

    shifted_metrics = []
    for item in metrics:
        updated = dict(item)
        samples = []
        for sample in item.get("samples", []):
            point = dict(sample)
            timestamp = point.get("timestamp")
            if timestamp:
                parsed = datetime.fromisoformat(str(timestamp).replace("Z", ""))
                point["timestamp"] = (parsed + offset).isoformat()
            samples.append(point)
        updated["samples"] = samples
        shifted_metrics.append(updated)

    return shifted_costs, shifted_metrics
