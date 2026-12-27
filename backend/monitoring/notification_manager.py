import uuid
from datetime import datetime, timezone
from typing import Dict, List, Tuple


class NotificationManager:
    def __init__(self) -> None:
        self._notifications: List[Dict] = []
        self._last_sent: Dict[Tuple[str, str, str], datetime] = {}

    def dispatch(
        self,
        goal_id: str,
        event_type: str,
        severity: str,
        message: str,
        cooldown_minutes: int = 60,
    ) -> Tuple[bool, bool]:
        """Returns (dispatched, deduplicated)."""
        if severity == "Normal":
            return False, False

        key = (goal_id, event_type, severity)
        now = datetime.now(timezone.utc)
        last = self._last_sent.get(key)
        if last and (now - last).total_seconds() < cooldown_minutes * 60:
            return False, True

        self._last_sent[key] = now
        self._notifications.append(
            {
                "notification_id": f"N-{uuid.uuid4().hex[:8].upper()}",
                "goal_id": goal_id,
                "severity": severity,
                "event_type": event_type,
                "message": message,
                "timestamp_iso": now.isoformat(),
                "acknowledged": False,
            }
        )
        return True, False

    def list_notifications(self, goal_id: str = None) -> List[Dict]:
        if goal_id:
            return [n for n in self._notifications if n["goal_id"] == goal_id]
        return list(self._notifications)
