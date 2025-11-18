from functools import wraps
from typing import Callable

from flask import jsonify


def api_route(fn: Callable):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except Exception as exc:  # noqa: BLE001
            return jsonify({"error": str(exc)}), 400

    return wrapper

