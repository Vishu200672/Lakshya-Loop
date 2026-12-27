from typing import Dict, Any


def evaluate_cashflow_resilience(
    monthly_contribution_inr: float,
    required_monthly_contribution_inr: float,
    essential_monthly_expenses_inr: float,
    monthly_net_income_inr: float = 0.0,
) -> Dict[str, Any]:
    """Evaluates contribution resilience and cash-flow cushion."""
    if monthly_net_income_inr > 0:
        disposable_surplus = max(0.0, monthly_net_income_inr - essential_monthly_expenses_inr)
    else:
        disposable_surplus = monthly_contribution_inr

    cushion = round(monthly_contribution_inr - required_monthly_contribution_inr, 2)
    resilience_ratio = (
        round(monthly_contribution_inr / required_monthly_contribution_inr, 2)
        if required_monthly_contribution_inr > 0
        else 99.0
    )

    return {
        "disposable_surplus_inr": round(disposable_surplus, 2),
        "contribution_cushion_inr": cushion,
        "resilience_ratio": resilience_ratio,
        "is_sustainable": monthly_contribution_inr <= disposable_surplus if monthly_net_income_inr > 0 else True,
    }
