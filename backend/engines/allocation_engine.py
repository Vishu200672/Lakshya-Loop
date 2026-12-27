from typing import Dict, Any, List


def evaluate_allocation_constraints(
    horizon_months: int,
    funding_feasibility_ratio: float,
    current_savings_inr: float,
    future_goal_target_inr: float,
    monthly_contribution_inr: float,
    essential_monthly_expenses_inr: float,
    risk_comfort: str,
    income_stability: str,
    reserve_coverage_months: float,
    liquidity_priority: str,
) -> Dict[str, Any]:
    """Evaluates 8-factor allocation constraints without relying on horizon alone."""
    constraints: List[str] = []
    notes: List[str] = []

    # Base glide-path cap on volatile/hybrid equity
    if horizon_months <= 12:
        max_equity = 0.0
        constraints.append("Horizon <= 12m: 0% volatile equity cap (capital preservation).")
    elif horizon_months <= 24:
        max_equity = 20.0
        constraints.append("Horizon 13-24m: Max 20% hybrid/equity exposure.")
    elif horizon_months <= 36:
        max_equity = 35.0
        constraints.append("Horizon 25-36m: Max 35% hybrid/equity exposure.")
    else:
        max_equity = 50.0
        constraints.append("Horizon > 36m: Max 50% hybrid/equity exposure.")

    if liquidity_priority == "strict_deadline":
        max_equity = min(max_equity, 15.0 if horizon_months > 12 else 0.0)
        constraints.append("Strict deadline: Tightened volatile-asset cap for exit liquidity.")

    if income_stability in ("variable", "freelance", "contract"):
        max_equity = max(0.0, max_equity - 10.0)
        constraints.append(f"Income stability ({income_stability}): Reduced equity cap by 10%.")

    if reserve_coverage_months < 4.0:
        max_equity = 0.0
        constraints.append("Emergency reserve < 4 months: Restricted to liquid/short-term debt.")

    if risk_comfort == "conservative":
        max_equity = min(max_equity, 10.0)
        constraints.append("Conservative risk comfort: Capped equity at 10%.")

    if funding_feasibility_ratio < 0.85:
        notes.append("Goal is underfunded; do not chase higher returns to close funding gap.")

    liquid_cash_pct = 25.0 if horizon_months <= 12 or reserve_coverage_months < 4.0 else 15.0
    hybrid_equity_pct = round(max_equity, 1)
    short_term_debt_pct = round(100.0 - liquid_cash_pct - hybrid_equity_pct, 1)

    return {
        "liquid_cash_pct": liquid_cash_pct,
        "short_term_debt_pct": short_term_debt_pct,
        "hybrid_equity_pct": hybrid_equity_pct,
        "constraints_applied": constraints,
        "suitability_notes": notes
        or ["Allocation constraints align with horizon, reserve health, and liquidity needs."],
    }
