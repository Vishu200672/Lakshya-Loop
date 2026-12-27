from typing import Dict, Any


def explain_projection_plain_language(projection: Dict[str, Any]) -> str:
    """Translates deterministic Goal Engine outputs into plain-language explanation."""
    target = projection["future_goal_target_inr"]
    total = projection["total_projected_value_inr"]
    gap = projection["funding_gap_inr"]
    req_pmt = projection["required_monthly_contribution_inr"]

    if gap <= 0:
        return (
            f"Your goal is on track. Accounting for inflation, your target at maturity is ₹{target:,.2f}. "
            f"Your existing savings and monthly contributions are projected to reach ₹{total:,.2f}, "
            f"leaving a buffer of ₹{abs(gap):,.2f} under disclosed illustrative assumptions."
        )
    return (
        f"Your inflation-adjusted target is ₹{target:,.2f}, while your current trajectory projects ₹{total:,.2f}. "
        f"This creates a funding shortfall of ₹{gap:,.2f}. Closing this gap at the current horizon would require "
        f"a monthly contribution of ₹{req_pmt:,.2f} (or extending the timeline / adjusting the target)."
    )
