from typing import List, Dict, Any
from backend.engines.goal_engine import calculate_required_monthly_contribution, calculate_fv_corpus


def generate_recovery_options(
    future_goal_target_inr: float,
    current_cost_inr: float,
    current_savings_inr: float,
    monthly_contribution_inr: float,
    horizon_months: int,
    illustrative_return_rate: float,
    funding_gap_inr: float,
    releasable_surplus_inr: float = 0.0,
) -> List[Dict[str, Any]]:
    """Generates transparent, non-coercive recovery alternatives (Appendix D)."""
    options: List[Dict[str, Any]] = []

    fv_corpus = calculate_fv_corpus(current_savings_inr, illustrative_return_rate, horizon_months)
    req_pmt = calculate_required_monthly_contribution(
        future_goal_target_inr, fv_corpus, illustrative_return_rate, horizon_months
    )
    extra_sip = max(0.0, round(req_pmt - monthly_contribution_inr, 2))
    options.append(
        {
            "lever": "update_sip",
            "title": "Increase Monthly SIP",
            "proposed_value": round(monthly_contribution_inr + extra_sip, 2),
            "unit": "INR/month",
            "trade_off_disclosure": (
                f"Requires +₹{extra_sip:,.0f}/month; reduces discretionary lifestyle spending today."
            ),
        }
    )

    # Estimate extra months needed at current SIP
    extra_months = max(1, int(round(funding_gap_inr / max(monthly_contribution_inr, 1.0))))
    options.append(
        {
            "lever": "extend_horizon",
            "title": "Extend Goal Horizon",
            "proposed_value": float(horizon_months + extra_months),
            "unit": "months",
            "trade_off_disclosure": (
                f"Delays goal achievement by ~{extra_months} months; reduces monthly pressure without extra risk."
            ),
        }
    )

    feasible_cost = max(0.0, round(current_cost_inr - funding_gap_inr, 2))
    options.append(
        {
            "lever": "lower_target",
            "title": "Adjust Target Scope",
            "proposed_value": feasible_cost,
            "unit": "INR",
            "trade_off_disclosure": (
                "Requires scaling down goal features or choosing a more economical option."
            ),
        }
    )

    if releasable_surplus_inr > 0:
        transfer = min(releasable_surplus_inr, funding_gap_inr)
        options.append(
            {
                "lever": "release_surplus",
                "title": "Release Reserve Surplus",
                "proposed_value": round(transfer, 2),
                "unit": "INR",
                "trade_off_disclosure": (
                    "Lowers emergency cushion back toward the minimum retained threshold."
                ),
            }
        )

    return options
