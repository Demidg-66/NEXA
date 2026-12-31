"""Telegram Web App initData verification.

Never trust initDataUnsafe on the client for authorization. Pass the raw
Telegram.WebApp.initData string to the backend and verify it here.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl


class TelegramAuthError(ValueError):
    """Raised when Telegram Web App initData is invalid."""


def verify_telegram_init_data(
    init_data: str,
    bot_token: str,
    *,
    max_age_seconds: int = 86_400,
) -> dict:
    if not init_data or not bot_token:
        raise TelegramAuthError("Missing initData or bot token")

    try:
        pairs = dict(parse_qsl(init_data, keep_blank_values=True, strict_parsing=True))
        received_hash = pairs.pop("hash")
        auth_date = int(pairs["auth_date"])
    except (ValueError, KeyError) as exc:
        raise TelegramAuthError("Malformed initData") from exc

    if abs(time.time() - auth_date) > max_age_seconds:
        raise TelegramAuthError("initData has expired")

    data_check_string = "\n".join(
        f"{key}={value}" for key, value in sorted(pairs.items())
    )
    secret_key = hmac.new(
        b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256
    ).digest()
    calculated_hash = hmac.new(
        secret_key, data_check_string.encode("utf-8"), hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(calculated_hash, received_hash):
        raise TelegramAuthError("Invalid initData signature")

    user_raw = pairs.get("user")
    if not user_raw:
        raise TelegramAuthError("Telegram user is missing")

    try:
        user = json.loads(user_raw)
        user_id = int(user["id"])
    except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
        raise TelegramAuthError("Invalid Telegram user payload") from exc

    return {"user": user, "user_id": user_id, "auth_date": auth_date}
