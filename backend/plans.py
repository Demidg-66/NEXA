"""NEXA plan definitions. Billing and entitlement persistence are separate."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Plan:
    code: str
    group_limit: int


PLANS = {
    "FREE": Plan("FREE", 2),
    "PRO": Plan("PRO", 4),
    "ULTRA": Plan("ULTRA", 10),
    "BUSINESS": Plan("BUSINESS", 50),
}


def get_group_limit(plan_code: str) -> int:
    """Return a safe limit; unknown or expired plans fall back to FREE."""
    return PLANS.get((plan_code or "").upper(), PLANS["FREE"]).group_limit
