from __future__ import annotations

from statistics import mean
from typing import Dict, List


def summarize_traffic(rows: List[dict]) -> dict:
    total_users = 0
    total_sessions = 0
    bounce_rates = []
    durations = []

    for row in rows:
        total_users += row.get("totalUsers", 0)
        total_sessions += row.get("sessions", 0)
        bounce_rates.append(row.get("bounceRate", 0))
        durations.append(row.get("averageSessionDuration", 0))

    trend = "stable"
    if len(rows) >= 2:
        first = rows[0].get("sessions", 0)
        last = rows[-1].get("sessions", 0)
        if last > first:
            trend = "increasing"
        elif last < first:
            trend = "decreasing"

    return {
        "total_users": int(total_users),
        "total_sessions": int(total_sessions),
        "bounce_rate": round(mean(bounce_rates), 2) if bounce_rates else 0,
        "avg_session_duration": round(mean(durations), 2) if durations else 0,
        "traffic_trend": trend,
    }


def normalize_search_console_rows(rows: List[dict]) -> List[dict]:
    formatted = []
    for row in rows:
        dimensions = row.get("keys", [])
        formatted.append(
            {
                "query": dimensions[0] if dimensions else "",
                "clicks": row.get("clicks", 0),
                "impressions": row.get("impressions", 0),
                "ctr": round(row.get("ctr", 0) * 100, 2),
                "position": round(row.get("position", 0), 2),
            }
        )
    return formatted

