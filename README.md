# NEXA

Telegram group-management project: Mini App interface and backend security foundations.

## Repository layout

- `miniapp/` — responsive Telegram Mini App interface (static frontend).
- `backend/security.py` — server-side validation of Telegram Web App `initData`.
- `backend/plans.py` — canonical plan limits.
- `.env.example` — names of required environment variables; never put real secrets in Git.

## Current plan limits

| Plan | Groups per owner |
|---|---:|
| FREE | 2 |
| PRO | 4 |
| ULTRA | 10 |
| BUSINESS | 50 |

## Important implementation status

This commit is a project foundation, **not a finished moderation bot or production Mini App**.
The frontend is currently a static interface. It does not yet load real groups, authenticate
against an API, process Telegram Stars payments, or enforce subscriptions. The backend currently
contains reusable security and plan-limit modules; API routes, persistence, bot handlers,
moderation features, billing, and deployment still need implementation.

## Local setup

1. Copy `.env.example` to `.env` and fill secrets locally.
2. Never commit `.env`, bot tokens, or provider API keys.
3. Build the backend and bot around the modules in `backend/`.
4. Configure the Telegram bot's Menu Button / Mini App URL only after the frontend is deployed
   and the backend authentication flow is connected.

## Security

Protected Mini App requests must send the raw `Telegram.WebApp.initData` value to the backend.
Validate it with `verify_telegram_init_data` on every authenticated session. Do not authorize
users using client-provided `initDataUnsafe` or a Telegram username.
