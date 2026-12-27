from datetime import datetime, timezone
from typing import Tuple


MAX_STALE_HOURS = 48.0


def validate_data_freshness(timestamp_iso: str) -> Tuple[bool, str]:
    """SEC-04: Stale market timestamps (>48h) halt automated severity alerts."""
    try:
        ts = datetime.fromisoformat(timestamp_iso.replace("Z", "+00:00"))
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)
        age_hours = (now - ts).total_seconds() / 3600.0
        if age_hours > MAX_STALE_HOURS:
            return False, f"Stale data ({age_hours:.1f}h old > {MAX_STALE_HOURS}h limit). Alert halted."
        return True, "Freshness verified."
    except ValueError:
        return False, "Invalid ISO timestamp format."
