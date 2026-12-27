from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Any


def _round_inr(val: float) -> float:
    return float(Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def calculate_inflation_adjusted_target(
    current_cost_inr: float,
    assumed_inflation_rate: float,
    horizon_months: int,
) -> float:
    years = horizon_months / 12.0
    fv_goal = current_cost_inr * ((1.0 + assumed_inflation_rate) ** years)
    return _round_inr(fv_goal)


def calculate_fv_corpus(
    current_savings_inr: float,
    illustrative_return_rate: float,
    horizon_months: int,
) -> float:
    r_m = illustrative_return_rate / 12.0
    fv_c = current_savings_inr * ((1.0 + r_m) ** horizon_months)
    return _round_inr(fv_c)


def calculate_fv_sip(
    monthly_contribution_inr: float,
    illustrative_return_rate: float,
    horizon_months: int,
) -> float:
    r_m = illustrative_return_rate / 12.0
    if r_m == 0.0:
        fv_sip = monthly_contribution_inr * horizon_months
    else:
        fv_sip = monthly_contribution_inr * ((((1.0 + r_m) ** horizon_months) - 1.0) / r_m)
    return _round_inr(fv_sip)


def calculate_required_monthly_contribution(
    future_goal_target_inr: float,
    fv_corpus_inr: float,
    illustrative_return_rate: float,
    horizon_months: int,
) -> float:
    if fv_corpus_inr >= future_goal_target_inr:
        return 0.0
    shortfall = future_goal_target_inr - fv_corpus_inr
    r_m = illustrative_return_rate / 12.0
    if r_m == 0.0:
        p_req = shortfall / horizon_months
    else:
        p_req = shortfall * (r_m / (((1.0 + r_m) ** horizon_months) - 1.0))
    return _round_inr(p_req)


def generate_compounding_schedule(
    current_savings_inr: float,
    monthly_contribution_inr: float,
    illustrative_return_rate: float,
    horizon_months: int,
    future_goal_target_inr: float,
) -> List[Dict[str, Any]]:
    r_m = illustrative_return_rate / 12.0
    balance = float(current_savings_inr)
    schedule: List[Dict[str, Any]] = []

    for m in range(1, horizon_months + 1):
        opening = balance
        interest = opening * r_m
        closing = opening + monthly_contribution_inr + interest
        pct_target = (closing / future_goal_target_inr * 100.0) if future_goal_target_inr > 0 else 0.0
        schedule.append(
            {
                "month": m,
                "opening_balance_inr": _round_inr(opening),
                "monthly_deposit_inr": _round_inr(monthly_contribution_inr),
                "interest_earned_inr": _round_inr(interest),
                "closing_balance_inr": _round_inr(closing),
                "percent_of_target": round(pct_target, 1),
            }
        )
        balance = closing

    return schedule


def evaluate_goal_projection(
    goal_id: str,
    current_cost_inr: float,
    horizon_months: int,
    current_savings_inr: float,
    monthly_contribution_inr: float,
    assumed_inflation_rate: float = 0.05,
    illustrative_return_rate: float = 0.066,
    include_schedule: bool = True,
) -> Dict[str, Any]:
    future_target = calculate_inflation_adjusted_target(
        current_cost_inr, assumed_inflation_rate, horizon_months
    )
    fv_corpus = calculate_fv_corpus(
        current_savings_inr, illustrative_return_rate, horizon_months
    )
    fv_sip = calculate_fv_sip(
        monthly_contribution_inr, illustrative_return_rate, horizon_months
    )
    total_projected = _round_inr(fv_corpus + fv_sip)
    funding_gap = _round_inr(future_target - total_projected)
    required_pmt = calculate_required_monthly_contribution(
        future_target, fv_corpus, illustrative_return_rate, horizon_months
    )

    if funding_gap <= 0:
        feasibility = "feasible"
    elif funding_gap <= future_target * 0.15:
        feasibility = "constrained"
    else:
        feasibility = "infeasible"

    result: Dict[str, Any] = {
        "goal_id": goal_id,
        "future_goal_target_inr": future_target,
        "projected_corpus_value_inr": fv_corpus,
        "projected_contributions_value_inr": fv_sip,
        "total_projected_value_inr": total_projected,
        "funding_gap_inr": funding_gap,
        "required_monthly_contribution_inr": required_pmt,
        "feasibility_status": feasibility,
        "assumptions_disclosed": True,
        "engine_version": "1.0.0-deterministic",
    }

    if include_schedule:
        result["schedule"] = generate_compounding_schedule(
            current_savings_inr,
            monthly_contribution_inr,
            illustrative_return_rate,
            horizon_months,
            future_target,
        )

    return result
