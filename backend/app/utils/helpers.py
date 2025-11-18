from __future__ import annotations

import base64
import hashlib
import json
from datetime import date, datetime, timedelta
from typing import Any, Dict, Optional, Tuple

from cryptography.fernet import Fernet, InvalidToken
from flask import current_app


def _get_fernet() -> Fernet:
    secret_key = current_app.config["SECRET_KEY"].encode()
    digest = hashlib.sha256(secret_key).digest()
    fernet_key = base64.urlsafe_b64encode(digest)
    return Fernet(fernet_key)


def encrypt_value(value: str | None) -> str | None:
    if not value:
        return None
    return _get_fernet().encrypt(value.encode()).decode()


def decrypt_value(value: str | None) -> str | None:
    if not value:
        return None
    try:
        return _get_fernet().decrypt(value.encode()).decode()
    except InvalidToken:
        return None


def parse_date_range(
    start_date: Optional[str],
    end_date: Optional[str],
    default_days: int = 30,
) -> Tuple[date, date]:
    today = date.today()
    if not start_date or not end_date:
        return today - timedelta(days=default_days), today
    return (
        datetime.strptime(start_date, "%Y-%m-%d").date(),
        datetime.strptime(end_date, "%Y-%m-%d").date(),
    )


def safe_json(value: Dict[str, Any]) -> Dict[str, Any]:
    return json.loads(json.dumps(value, default=str))

