from __future__ import annotations

from typing import Any, Dict, List

from flask import current_app
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build


def get_search_console_client(refresh_token: str):
    credentials = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=current_app.config["GOOGLE_CLIENT_ID"],
        client_secret=current_app.config["GOOGLE_CLIENT_SECRET"],
        scopes=current_app.config["GOOGLE_SCOPES"],
    )
    credentials.refresh(Request())
    return build("searchconsole", "v1", credentials=credentials)


def fetch_search_analytics(
    refresh_token: str,
    site_url: str,
    start_date: str,
    end_date: str,
    dimensions: List[str] | None = None,
    row_limit: int = 100,
) -> Dict[str, Any]:
    client = get_search_console_client(refresh_token)
    body = {
        "startDate": start_date,
        "endDate": end_date,
        "dimensions": dimensions or ["date"],
        "rowLimit": row_limit,
    }
    response = (
        client.searchanalytics()
        .query(siteUrl=site_url, body=body)
        .execute()
    )
    return response


def fetch_top_queries(
    refresh_token: str,
    site_url: str,
    start_date: str,
    end_date: str,
    limit: int = 100,
) -> List[Dict[str, Any]]:
    data = fetch_search_analytics(
        refresh_token,
        site_url,
        start_date,
        end_date,
        dimensions=["query"],
        row_limit=limit,
    )
    return data.get("rows", [])


def fetch_top_pages(
    refresh_token: str,
    site_url: str,
    start_date: str,
    end_date: str,
    limit: int = 50,
) -> List[Dict[str, Any]]:
    data = fetch_search_analytics(
        refresh_token,
        site_url,
        start_date,
        end_date,
        dimensions=["page"],
        row_limit=limit,
    )
    return data.get("rows", [])


def fetch_indexing_status(refresh_token: str, site_url: str) -> Dict[str, Any]:
    client = get_search_console_client(refresh_token)
    return (
        client.urlInspection()
        .index()
        .inspect(
            body={
                "inspectionUrl": site_url,
                "siteUrl": site_url,
            }
        )
        .execute()
    )

