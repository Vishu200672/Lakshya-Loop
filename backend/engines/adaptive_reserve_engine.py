from typing import Dict, Any, Optional


def calculate_adaptive_reserve(
    essential_monthly_expenses_inr: float,
    coverage_months_target: float,
    reserve_balance_inr: float,
    minimum_reserve_to_retain_inr: Optional[float] = None,
) -> Dict[str, Any]:
    """Computes three-pool reserve target, reserve_gap, and releasable_surplus."""
    reserve_target = round(essential_monthly_expenses_inr * coverage_months_target, 2)
    min_retain = (
        round(minimum_reserve_to_retain_inr, 2)
        if minimum_reserve_to_retain_inr is not None
        else reserve_target
    )

    reserve_gap = round(max(0.0, reserve_target - reserve_balance_inr), 2)
    releasable_surplus = round(max(0.0, reserve_balance_inr - min_retain), 2)
    coverage_months = (
        round(reserve_balance_inr / essential_monthly_expenses_inr, 2)
        if essential_monthly_expenses_inr > 0
        else 0.0
    )

    ratio = (reserve_balance_inr / reserve_target) if reserve_target > 0 else 1.0
    if ratio >= 1.0:
        status = "healthy"
    elif ratio >= 0.60:
        status = "attention"
    else:
        status = "critical"

    return {
        "reserve_target_inr": reserve_target,
        "reserve_balance_inr": round(reserve_balance_inr, 2),
        "minimum_reserve_to_retain_inr": min_retain,
        "reserve_gap_inr": reserve_gap,
        "releasable_surplus_inr": releasable_surplus,
        "coverage_months": coverage_months,
        "status": status,
    }
