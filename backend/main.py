import json
import uuid
from datetime import date
from pathlib import Path
from typing import Dict, List
from fastapi import FastAPI, HTTPException

from backend.models.schemas import (
    GoalInputSchema,
    GoalProjectionRequest,
    GoalProjectionResponse,
    ReserveCalculationRequest,
    ReserveCalculationResult,
    AllocationEvaluationRequest,
    AllocationEvaluationResult,
    ScenarioSimulationRequest,
    ScenarioSimulationResponse,
    EventEvaluationRequest,
    EventEvaluationResponse,
    NotificationRecord,
    ApprovalRequest,
    ApprovalRecordSchema,
)
from backend.engines.goal_engine import evaluate_goal_projection
from backend.engines.adaptive_reserve_engine import calculate_adaptive_reserve
from backend.engines.allocation_engine import evaluate_allocation_constraints
from backend.engines.stress_test_engine import run_stress_simulation
from backend.monitoring.event_detector import validate_data_freshness
from backend.monitoring.severity_classifier import classify_event_severity
from backend.monitoring.notification_manager import NotificationManager
from backend.approvals.approval_manager import ApprovalManager

app = FastAPI(
    title="LakshyaLoop API",
    description="AI-Powered Goal-First Financial Planning & Adaptive Monitoring (Deterministic Core)",
    version="1.0.0",
)

# In-memory store seeded with G-101 from data/sample_scenarios.json
GOALS_DB: Dict[str, Dict] = {}
notification_manager = NotificationManager()
approval_manager = ApprovalManager()

_sample_path = Path(__file__).resolve().parent.parent / "data" / "sample_scenarios.json"
if _sample_path.exists():
    with open(_sample_path, "r", encoding="utf-8") as f:
        _data = json.load(f)
        if "baseline_profile" in _data:
            GOALS_DB[_data["baseline_profile"]["goal_id"]] = _data["baseline_profile"]


@app.get("/")
def root():
    return {
        "service": "LakshyaLoop API",
        "status": "running",
        "docs_url": "/docs",
    }


@app.post("/goals")
def create_goal(goal: GoalInputSchema):
    goal_id = goal.goal_id or f"G-{uuid.uuid4().hex[:6].upper()}"
    today = date.today()
    horizon_months = max(
        1,
        (goal.target_date.year - today.year) * 12 + (goal.target_date.month - today.month),
    )
    record = goal.model_dump()
    record["goal_id"] = goal_id
    record["horizon_months"] = horizon_months
    GOALS_DB[goal_id] = record
    return {"goal_id": goal_id, "status": "created", "horizon_months": horizon_months}


@app.get("/goals/{goal_id}")
def get_goal(goal_id: str):
    if goal_id not in GOALS_DB:
        raise HTTPException(status_code=404, detail="Goal not found")
    return GOALS_DB[goal_id]


@app.post("/goals/{goal_id}/projection", response_model=GoalProjectionResponse)
def project_goal(goal_id: str, req: GoalProjectionRequest):
    result = evaluate_goal_projection(
        goal_id=goal_id,
        current_cost_inr=req.current_cost_inr,
        horizon_months=req.horizon_months,
        current_savings_inr=req.current_savings_inr,
        monthly_contribution_inr=req.monthly_contribution_inr,
        assumed_inflation_rate=req.assumed_inflation_rate,
        illustrative_return_rate=req.illustrative_return_rate,
        include_schedule=True,
    )
    return result


@app.post("/reserve/calculate", response_model=ReserveCalculationResult)
def calculate_reserve(req: ReserveCalculationRequest):
    return calculate_adaptive_reserve(
        essential_monthly_expenses_inr=req.essential_monthly_expenses_inr,
        coverage_months_target=req.coverage_months_target,
        reserve_balance_inr=req.reserve_balance_inr,
        minimum_reserve_to_retain_inr=req.minimum_reserve_to_retain_inr,
    )


@app.post("/allocation/evaluate", response_model=AllocationEvaluationResult)
def evaluate_allocation(req: AllocationEvaluationRequest):
    return evaluate_allocation_constraints(
        horizon_months=req.horizon_months,
        funding_feasibility_ratio=req.funding_feasibility_ratio,
        current_savings_inr=req.current_savings_inr,
        future_goal_target_inr=req.future_goal_target_inr,
        monthly_contribution_inr=req.monthly_contribution_inr,
        essential_monthly_expenses_inr=req.essential_monthly_expenses_inr,
        risk_comfort=req.risk_comfort,
        income_stability=req.income_stability,
        reserve_coverage_months=req.reserve_coverage_months,
        liquidity_priority=req.liquidity_priority,
    )


@app.post("/scenarios/simulate", response_model=ScenarioSimulationResponse)
def simulate_scenario(req: ScenarioSimulationRequest):
    if req.goal_id not in GOALS_DB:
        raise HTTPException(status_code=404, detail="Goal not found")
    twin_state = GOALS_DB[req.goal_id]
    return run_stress_simulation(
        twin_state=twin_state,
        scenario_type=req.scenario_type,
        magnitude=req.magnitude,
    )


@app.post("/events/evaluate", response_model=EventEvaluationResponse)
def evaluate_event(req: EventEvaluationRequest):
    if req.goal_id not in GOALS_DB:
        raise HTTPException(status_code=404, detail="Goal not found")
    fresh, freshness_msg = validate_data_freshness(req.timestamp_iso)
    if not fresh:
        return EventEvaluationResponse(
            goal_id=req.goal_id,
            event_type=req.event_type,
            freshness_valid=False,
            severity="Normal",
            material_impact=False,
            message=freshness_msg,
            notification_dispatched=False,
            deduplicated=False,
        )

    horizon = GOALS_DB[req.goal_id].get("horizon_months", 24)
    severity = classify_event_severity(req.event_type, req.metric_value, horizon)
    material = severity in ("Attention", "Critical")
    msg = f"Pakka Pulse [{severity}]: {req.event_type} measured at {req.metric_value}."
    dispatched, dedup = notification_manager.dispatch(
        goal_id=req.goal_id,
        event_type=req.event_type,
        severity=severity,
        message=msg,
    )
    return EventEvaluationResponse(
        goal_id=req.goal_id,
        event_type=req.event_type,
        freshness_valid=True,
        severity=severity,
        material_impact=material,
        message=msg,
        notification_dispatched=dispatched,
        deduplicated=dedup,
    )


@app.get("/notifications", response_model=List[NotificationRecord])
def get_notifications(goal_id: str = None):
    return notification_manager.list_notifications(goal_id=goal_id)


@app.post("/approvals", response_model=ApprovalRecordSchema)
def record_approval(req: ApprovalRequest):
    if req.goal_id not in GOALS_DB:
        raise HTTPException(status_code=404, detail="Goal not found")
    if req.customer_decision == "approved" and not req.disclosure_acknowledged:
        raise HTTPException(
            status_code=403,
            detail="Explicit disclosure acknowledgment is required before approving plan changes.",
        )

    record = approval_manager.record_decision(
        goal_id=req.goal_id,
        proposed_action_type=req.proposed_action_type,
        customer_decision=req.customer_decision,
        disclosure_acknowledged=req.disclosure_acknowledged,
    )

    if record["plan_updated"]:
        goal = GOALS_DB[req.goal_id]
        if req.proposed_action_type == "update_sip":
            goal["monthly_contribution_inr"] = req.proposed_value
        elif req.proposed_action_type == "extend_horizon":
            goal["horizon_months"] = int(req.proposed_value)
        elif req.proposed_action_type == "lower_target":
            goal["current_cost_inr"] = req.proposed_value
        elif req.proposed_action_type == "release_surplus":
            goal["current_savings_inr"] += req.proposed_value

    return record
