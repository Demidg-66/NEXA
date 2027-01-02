import hashlib
import hmac
import json
import os
import sqlite3
import time
from urllib.parse import parse_qsl

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
OWNER_TELEGRAM_ID = os.environ.get("OWNER_TELEGRAM_ID", "")
DATABASE_PATH = os.environ.get("DATABASE_PATH", "nexa.sqlite3")

PLAN_LIMITS = {"FREE": 2, "PRO": 4, "ULTRA": 10, "BUSINESS": 50}

app = FastAPI(title="NEXA API", version="0.1.0")


def db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                username TEXT,
                plan TEXT NOT NULL DEFAULT 'FREE',
                created_at INTEGER NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS groups (
                chat_id INTEGER PRIMARY KEY,
                owner_id INTEGER NOT NULL,
                title TEXT,
                active INTEGER NOT NULL DEFAULT 1,
                created_at INTEGER NOT NULL
            )
        """)


@app.on_event("startup")
def startup():
    init_db()


def verify_telegram_init_data(init_data: str) -> dict:
    if not BOT_TOKEN:
        raise HTTPException(status_code=503, detail="Telegram authentication is not configured")

    try:
        pairs = dict(parse_qsl(init_data, keep_blank_values=True, strict_parsing=True))
        received_hash = pairs.pop("hash")
    except (ValueError, KeyError):
        raise HTTPException(status_code=401, detail="Invalid Telegram initData")

    check_string = "\n".join(f"{key}={value}" for key, value in sorted(pairs.items()))
    secret_key = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
    calculated_hash = hmac.new(secret_key, check_string.encode(), hashlib.sha256).hexdigest()

    if not hmac.compare_digest(calculated_hash, received_hash):
        raise HTTPException(status_code=401, detail="Telegram signature check failed")

    auth_date = int(pairs.get("auth_date", "0"))
    if not auth_date or abs(int(time.time()) - auth_date) > 86400:
        raise HTTPException(status_code=401, detail="Telegram initData has expired")

    try:
        user = json.loads(pairs["user"])
        telegram_id = int(user["id"])
    except (KeyError, ValueError, TypeError, json.JSONDecodeError):
        raise HTTPException(status_code=401, detail="Telegram user data is invalid")

    return {"id": telegram_id, "username": user.get("username", "")}


class TelegramAuthRequest(BaseModel):
    init_data: str


@app.get("/health")
def health():
    return {"ok": True, "service": "nexa-api", "version": "0.1.0"}


@app.post("/api/auth/telegram")
def telegram_auth(payload: TelegramAuthRequest):
    user = verify_telegram_init_data(payload.init_data)
    with db() as conn:
        conn.execute(
            """INSERT INTO users (telegram_id, username, created_at)
               VALUES (?, ?, ?)
               ON CONFLICT(telegram_id) DO UPDATE SET username=excluded.username""",
            (user["id"], user["username"], int(time.time())),
        )
        row = conn.execute(
            "SELECT telegram_id, username, plan FROM users WHERE telegram_id = ?",
            (user["id"],),
        ).fetchone()

    is_owner = bool(OWNER_TELEGRAM_ID) and str(user["id"]) == OWNER_TELEGRAM_ID
    return {
        "authenticated": True,
        "user": {"telegram_id": row["telegram_id"], "username": row["username"]},
        "plan": row["plan"],
        "group_limit": PLAN_LIMITS.get(row["plan"], 2),
        "role": "OWNER" if is_owner else "USER",
    }


@app.get("/api/me")
def me(x_telegram_init_data: str = Header(default="", alias="X-Telegram-Init-Data")):
    user = verify_telegram_init_data(x_telegram_init_data)
    with db() as conn:
        row = conn.execute(
            "SELECT telegram_id, username, plan FROM users WHERE telegram_id = ?",
            (user["id"],),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="User is not registered")
    return {
        "telegram_id": row["telegram_id"],
        "username": row["username"],
        "plan": row["plan"],
        "group_limit": PLAN_LIMITS.get(row["plan"], 2),
    }
