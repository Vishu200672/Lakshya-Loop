import uuid
from datetime import datetime, timezone
from typing import Dict, List


class ApprovalManager:
    """SEC-03 & SEC-06: Explicit consent gate & append-only audit log."""

    def __init__(self) -> None:
        self._audit_log: List[Dict] = []

    def record_decision(
        self,
        goal_id: str,
        proposed_action_type: str,
        customer_decision: str,
        disclosure_acknowledged: bool,
        notes: str = "",
    ) -> Dict:
        plan_updated = customer_decision == "approved" and disclosure_acknowledged
        record = {
            "approval_id": f"APR-{uuid.uuid4().hex[:8].upper()}",
            "goal_id": goal_id,
            "proposed_action_type": proposed_action_type,
            "customer_decision": customer_decision,
            "decision_timestamp_iso": datetime.now(timezone.utc).isoformat(),
            "disclosure_acknowledged": disclosure_acknowledged,
            "plan_updated": plan_updated,
            "notes": notes,
        }
        # Append-only log
        self._audit_log.append(record)
        return record

    def get_audit_log(self, goal_id: str = None) -> List[Dict]:
        if goal_id:
            return [r for r in self._audit_log if r["goal_id"] == goal_id]
        return list(self._audit_log)
