import copy
from typing import Dict, Any
from backend.engines.goal_engine import evaluate_goal_projection
from backend.engines.recovery_engine import generate_recovery_options


def run_stress_simulation(
    twin_state: Dict[str, Any],
    scenario_type: str,
    magnitude: float,
) -> Dict[str, Any]:
    """Runs deterministic shock simulation on a cloned Digital Twin snapshot."""
    baseline = evaluate_goal_projection(
        goal_id=twin_state["goal_id"],
        current_cost_inr=twin_state["current_cost_inr"],
        horizon_months=twin_state["horizon_months"],
        current_savings_inr=twin_state["current_savings_inr"],
        monthly_contribution_inr=twin_state["monthly_contribution_inr"],
        assumed_inflation_rate=twin_state.get("assumed_inflation_rate", 0.05),
        illustrative_return_rate=twin_state.get("illustrative_return_rate", 0.066),
        include_schedule=False,
    )

    cloned = copy.deepcopy(twin_state)
    cost = cloned["current_cost_inr"]
    horizon = cloned["horizon_months"]
    savings = cloned["current_savings_inr"]
    sip = cloned["monthly_contribution_inr"]
    infl = cloned.get("assumed_inflation_rate", 0.05)
    ret = cloned.get("illustrative_return_rate", 0.066)

    if scenario_type == "market_decline":
        savings = max(0.0, savings * (1.0 - abs(magnitude)))
    elif scenario_type == "market_rally":
        savings = savings * (1.0 + abs(magnitude))
    elif scenario_type == "goal_cost_escalation":
        cost = cost * (1.0 + abs(magnitude))
    elif scenario_type == "income_interruption":
        pause_months = min(int(abs(magnitude)), horizon)
        effective_sip = sip * ((horizon - pause_months) / horizon)
        sip = effective_sip
    elif scenario_type == "sip_reduction":
        sip = max(0.0, sip - abs(magnitude))
    elif scenario_type == "sip_step_up":
        sip = sip + abs(magnitude)
    elif scenario_type == "windfall":
        savings = savings + abs(magnitude)
    elif scenario_type == "medical_expense":
        # Hits emergency reserve first; goal pool untouched unless reserve exhausted
        pass

    scenario = evaluate_goal_projection(
        goal_id=cloned["goal_id"],
        current_cost_inr=cost,
        horizon_months=horizon,
        current_savings_inr=savings,
        monthly_contribution_inr=sip,
        assumed_inflation_rate=infl,
        illustrative_return_rate=ret,
        include_schedule=False,
    )

    delta_fv = round(scenario["total_projected_value_inr"] - baseline["total_projected_value_inr"], 2)
    gap = scenario["funding_gap_inr"]
    target = scenario["future_goal_target_inr"]

    if gap <= 0:
        severity = "Normal"
    elif gap <= target * 0.10:
        severity = "Attention"
    else:
        severity = "Critical"

    recovery_options = []
    if gap > 0:
        recovery_options = generate_recovery_options(
            future_goal_target_inr=target,
            current_cost_inr=cost,
            current_savings_inr=savings,
            monthly_contribution_inr=sip,
            horizon_months=horizon,
            illustrative_return_rate=ret,
            funding_gap_inr=gap,
            releasable_surplus_inr=cloned.get("releasable_surplus_inr", 0.0),
        )

    return {
        "goal_id": twin_state["goal_id"],
        "scenario_type": scenario_type,
        "baseline_future_target_inr": baseline["future_goal_target_inr"],
        "baseline_projected_fv_inr": baseline["total_projected_value_inr"],
        "baseline_gap_inr": baseline["funding_gap_inr"],
        "scenario_future_target_inr": scenario["future_goal_target_inr"],
        "scenario_projected_fv_inr": scenario["total_projected_value_inr"],
        "scenario_gap_inr": gap,
        "delta_fv_inr": delta_fv,
        "severity": severity,
        "live_plan_modified": False,
        "recovery_options": recovery_options,
    }
