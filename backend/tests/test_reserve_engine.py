from backend.engines.adaptive_reserve_engine import calculate_adaptive_reserve


def test_tc03_reserve_shortfall():
    """TC-03: Target=90000, Balance=60000 -> reserve_gap=30000, surplus=0."""
    res = calculate_adaptive_reserve(
        essential_monthly_expenses_inr=15000.0,
        coverage_months_target=6.0,
        reserve_balance_inr=60000.0,
        minimum_reserve_to_retain_inr=60000.0,
    )
    assert res["reserve_target_inr"] == 90000.0
    assert res["reserve_gap_inr"] == 30000.0
    assert res["releasable_surplus_inr"] == 0.0


def test_tc04_reserve_surplus():
    """TC-04: Balance=110000, Min=80000 -> releasable_surplus=30000."""
    res = calculate_adaptive_reserve(
        essential_monthly_expenses_inr=15000.0,
        coverage_months_target=6.0,
        reserve_balance_inr=110000.0,
        minimum_reserve_to_retain_inr=80000.0,
    )
    assert res["releasable_surplus_inr"] == 30000.0
