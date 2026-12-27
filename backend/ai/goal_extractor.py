import re
from typing import Dict, Any


def extract_goal_from_text(prompt: str) -> Dict[str, Any]:
    """Extracts structured goal fields from natural language (offline deterministic parser)."""
    amount_match = re.search(r"(?:₹|rs\.?|inr)?\s*([\d,]+)", prompt, re.IGNORECASE)
    cost = 120000.0
    if amount_match:
        raw = amount_match.group(1).replace(",", "")
        if raw.isdigit() and float(raw) >= 1000:
            cost = float(raw)

    months_match = re.search(r"(\d+)\s*(?:months?|mos?)", prompt, re.IGNORECASE)
    years_match = re.search(r"(\d+)\s*(?:years?|yrs?)", prompt, re.IGNORECASE)
    horizon_months = 24
    if months_match:
        horizon_months = int(months_match.group(1))
    elif years_match:
        horizon_months = int(years_match.group(1)) * 12

    return {
        "goal_name": prompt.strip()[:80] if prompt.strip() else "Custom Financial Goal",
        "current_cost_inr": cost,
        "horizon_months": max(6, min(36, horizon_months)),
        "requires_user_confirmation": True,
    }
