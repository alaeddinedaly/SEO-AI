from __future__ import annotations

import json
from typing import Any, Dict, List

import google.generativeai as genai
from flask import current_app

PROMPT_TEMPLATE = """You are an expert SEO analyst. Analyze the following website data and provide 5-10 actionable SEO recommendations:

Traffic Summary:
- Total Users: {total_users}
- Bounce Rate: {bounce_rate}%
- Avg Session Duration: {avg_session_duration}s
- Traffic Trend: {traffic_trend}

Top Keywords:
{keywords_formatted}

Top Pages:
{pages_formatted}

Traffic Sources:
{sources_formatted}

Provide recommendations in the following JSON format:
[
  {{
    "title": "Recommendation Title",
    "description": "Detailed explanation",
    "priority": "high/medium/low",
    "category": "content/technical/keywords/links",
    "estimated_impact": "Brief impact description"
  }}
]

Focus on: keyword optimization, content improvements, technical SEO, user experience, and traffic source diversification.
"""


def format_section(items: List[Dict[str, Any]], fields: List[str]) -> str:
    if not items:
        return "- None provided"
    lines = []
    for item in items:
        parts = [f"{field}: {item.get(field, 0)}" for field in fields]
        lines.append("- " + ", ".join(parts))
    return "\n".join(lines)


def _get_model() -> genai.GenerativeModel:
    api_key = current_app.config.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Gemini API key is not configured.")
    genai.configure(api_key=api_key)
    return genai.GenerativeModel(model_name="gemini-1.5-flash")


def generate_seo_recommendations(analytics_data: dict, search_console_data: dict) -> List[dict]:
    model = _get_model()
    keywords = search_console_data.get("top_keywords", [])
    top_pages = analytics_data.get("top_pages", [])
    traffic_sources = analytics_data.get("traffic_sources", [])

    prompt = PROMPT_TEMPLATE.format(
        total_users=analytics_data["traffic_summary"]["total_users"],
        bounce_rate=analytics_data["traffic_summary"]["bounce_rate"],
        avg_session_duration=analytics_data["traffic_summary"]["avg_session_duration"],
        traffic_trend=analytics_data["traffic_summary"]["traffic_trend"],
        keywords_formatted=format_section(
            keywords,
            ["query", "clicks", "impressions", "ctr", "position"],
        ),
        pages_formatted=format_section(top_pages, ["page", "views", "bounce_rate"]),
        sources_formatted=format_section(traffic_sources, ["source", "medium", "sessions"]),
    )

    response = model.generate_content(prompt, generation_config={"temperature": 0.2})
    content = response.text or ""
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return []

