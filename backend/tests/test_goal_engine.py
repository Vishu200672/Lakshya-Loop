from backend.engines.goal_engine import (
    calculate_inflation_adjusted_target,
    evaluate_goal_projection,
)


def test_tc01_inflation_target():
    """TC-01: PV=120000, i=5%, t=2 yrs -> future_goal == 132300.00 exactly."""
    future_goal = calculate_inflation_adjusted_target(
        current_cost_inr=120000.0,
        assumed_inflation_rate=0.05,
        horizon_months=24,
    )
    assert future_goal == 132300.00


def test_tc02_zero_return_edge():
    """TC-02: r=0%, C=40k, P=5k, n=12 -> FV_total == 100000.00 (no division-by-zero)."""
    res = evaluate_goal_projection(
        goal_id="G-ZERO",
        current_cost_inr=100000.0,
        horizon_months=12,
        current_savings_inr=40000.0,
        monthly_contribution_inr=5000.0,
        assumed_inflation_rate=0.0,
        illustrative_return_rate=0.0,
        include_schedule=False,
    )
    assert res["total_projected_value_inr"] == 100000.00
    assert res["funding_gap_inr"] == 0.00
    assert res["feasibility_status"] == "feasible"
