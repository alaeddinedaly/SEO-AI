from __future__ import annotations

from typing import Any, Dict, List

from flask import current_app
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (
    DateRange,
    Dimension,
    Metric,
    RunReportRequest,
)
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials


def build_credentials(refresh_token: str) -> Credentials:
    creds = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=current_app.config["GOOGLE_CLIENT_ID"],
        client_secret=current_app.config["GOOGLE_CLIENT_SECRET"],
        scopes=current_app.config["GOOGLE_SCOPES"],
    )
    creds.refresh(Request())
    return creds


def get_ga4_client(refresh_token: str) -> BetaAnalyticsDataClient:
    credentials = build_credentials(refresh_token)
    return BetaAnalyticsDataClient(credentials=credentials)


def _run_report(
    client: BetaAnalyticsDataClient,
    property_id: str,
    metrics: List[Metric],
    dimensions: List[Dimension],
    start_date: str,
    end_date: str,
) -> Dict[str, Any]:
    request = RunReportRequest(
        property=f"properties/{property_id}",
        date_ranges=[DateRange(start_date=start_date, end_date=end_date)],
        metrics=metrics,
        dimensions=dimensions,
    )
    response = client.run_report(request)
    rows = []
    for row in response.rows:
        row_data = {}
        for idx, dimension in enumerate(dimensions):
            row_data[dimension.name] = row.dimension_values[idx].value
        for idx, metric in enumerate(metrics):
            row_data[metric.name] = float(row.metric_values[idx].value)
        rows.append(row_data)
    return {"rows": rows, "metadata": response.metadata}


def fetch_traffic_data(
    refresh_token: str,
    property_id: str,
    start_date: str,
    end_date: str,
) -> Dict[str, Any]:
    client = get_ga4_client(refresh_token)
    metrics = [
        Metric(name="sessions"),
        Metric(name="totalUsers"),
        Metric(name="screenPageViews"),
        Metric(name="bounceRate"),
        Metric(name="averageSessionDuration"),
    ]
    dimensions = [Dimension(name="date")]
    return _run_report(client, property_id, metrics, dimensions, start_date, end_date)


def fetch_top_pages(
    refresh_token: str,
    property_id: str,
    start_date: str,
    end_date: str,
    limit: int = 10,
) -> List[Dict[str, Any]]:
    client = get_ga4_client(refresh_token)
    metrics = [
        Metric(name="screenPageViews"),
        Metric(name="sessions"),
        Metric(name="bounceRate"),
    ]
    dimensions = [Dimension(name="pagePath")]
    response = _run_report(client, property_id, metrics, dimensions, start_date, end_date)
    return response["rows"][:limit]


def fetch_traffic_sources(
    refresh_token: str,
    property_id: str,
    start_date: str,
    end_date: str,
) -> List[Dict[str, Any]]:
    client = get_ga4_client(refresh_token)
    metrics = [Metric(name="sessions")]
    dimensions = [Dimension(name="sessionSource"), Dimension(name="sessionMedium")]
    response = _run_report(client, property_id, metrics, dimensions, start_date, end_date)
    total_sessions = sum(row.get("sessions", 0) for row in response["rows"])
    for row in response["rows"]:
        sessions = row.get("sessions", 0)
        row["percentage"] = round((sessions / total_sessions) * 100, 2) if total_sessions else 0
    return response["rows"]


def fetch_user_demographics(
    refresh_token: str,
    property_id: str,
    start_date: str,
    end_date: str,
) -> Dict[str, Any]:
    client = get_ga4_client(refresh_token)
    metrics = [Metric(name="sessions")]
    dimensions = [Dimension(name="country"), Dimension(name="gender"), Dimension(name="age")]
    response = _run_report(client, property_id, metrics, dimensions, start_date, end_date)
    return response["rows"]

