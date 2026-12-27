from datetime import date, datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class GoalInputSchema(BaseModel):
    goal_id: Optional[str] = None
    goal_name: str = Field(..., min_length=2, max_length=100)
    current_cost_inr: float = Field(..., gt=0)
    target_date: date
    current_savings_inr: float = Field(..., ge=0)
    monthly_contribution_inr: float = Field(..., ge=0)
    essential_monthly_expenses_inr: float = Field(..., gt=0)
    income_stability: Literal["fixed_salaried", "variable", "freelance", "contract"]
    risk_comfort: Literal["conservative", "moderate", "balanced"]
    liquidity_priority: Literal["strict_deadline", "flexible_timeline"]
    assumed_inflation_rate: float = Field(default=0.05, ge=0.0, le=0.20)
    illustrative_return_rate: float = Field(default=0.066, ge=0.0, le=0.20)


class GoalProjectionRequest(BaseModel):
    current_cost_inr: float = Field(..., gt=0)
    horizon_months: int = Field(..., ge=1, le=360)
    current_savings_inr: float = Field(..., ge=0)
    monthly_contribution_inr: float = Field(..., ge=0)
    assumed_inflation_rate: float = Field(default=0.05, ge=0.0, le=0.20)
    illustrative_return_rate: float = Field(default=0.066, ge=0.0, le=0.20)


class ScheduleCheckpoint(BaseModel):
    month: int
    opening_balance_inr: float
    monthly_deposit_inr: float
    interest_earned_inr: float
    closing_balance_inr: float
    percent_of_target: float


class GoalProjectionResponse(BaseModel):
    goal_id: str
    future_goal_target_inr: float
    projected_corpus_value_inr: float
    projected_contributions_value_inr: float
    total_projected_value_inr: float
    funding_gap_inr: float
    required_monthly_contribution_inr: float
    feasibility_status: Literal["feasible", "constrained", "infeasible"]
    assumptions_disclosed: bool = True
    engine_version: str = "1.0.0-deterministic"
    schedule: Optional[List[ScheduleCheckpoint]] = None


class ReserveCalculationRequest(BaseModel):
    essential_monthly_expenses_inr: float = Field(..., gt=0)
    coverage_months_target: float = Field(default=6.0, ge=1.0, le=24.0)
    reserve_balance_inr: float = Field(..., ge=0)
    minimum_reserve_to_retain_inr: Optional[float] = Field(default=None, ge=0)
    near_term_commitments_inr: float = Field(default=0.0, ge=0)


class ReserveCalculationResult(BaseModel):
    reserve_target_inr: float
    reserve_balance_inr: float
    minimum_reserve_to_retain_inr: float
    reserve_gap_inr: float
    releasable_surplus_inr: float
    coverage_months: float
    status: Literal["healthy", "attention", "critical"]


class AllocationEvaluationRequest(BaseModel):
    horizon_months: int = Field(..., ge=1, le=360)
    funding_feasibility_ratio: float = Field(..., ge=0)
    current_savings_inr: float = Field(..., ge=0)
    future_goal_target_inr: float = Field(..., gt=0)
    monthly_contribution_inr: float = Field(..., ge=0)
    essential_monthly_expenses_inr: float = Field(..., gt=0)
    risk_comfort: Literal["conservative", "moderate", "balanced"]
    income_stability: Literal["fixed_salaried", "variable", "freelance", "contract"]
    reserve_coverage_months: float = Field(..., ge=0)
    liquidity_priority: Literal["strict_deadline", "flexible_timeline"]


class AllocationEvaluationResult(BaseModel):
    liquid_cash_pct: float
    short_term_debt_pct: float
    hybrid_equity_pct: float
    constraints_applied: List[str]
    suitability_notes: List[str]
    validation_disclaimer: str = (
        "Illustrative allocation constraints only. Requires formal financial, suitability, "
        "and regulatory validation before real-world deployment."
    )


class ScenarioSimulationRequest(BaseModel):
    goal_id: str
    scenario_type: Literal[
        "market_decline",
        "market_rally",
        "income_interruption",
        "medical_expense",
        "goal_cost_escalation",
        "sip_reduction",
        "sip_step_up",
        "windfall",
    ]
    magnitude: float = Field(..., description="Percentage (e.g. 0.15), months (e.g. 3), or INR amount")


class RecoveryOption(BaseModel):
    lever: Literal["update_sip", "extend_horizon", "lower_target", "release_surplus"]
    title: str
    proposed_value: float
    unit: str
    trade_off_disclosure: str


class ScenarioSimulationResponse(BaseModel):
    goal_id: str
    scenario_type: str
    baseline_future_target_inr: float
    baseline_projected_fv_inr: float
    baseline_gap_inr: float
    scenario_future_target_inr: float
    scenario_projected_fv_inr: float
    scenario_gap_inr: float
    delta_fv_inr: float
    severity: Literal["Normal", "Attention", "Critical"]
    live_plan_modified: bool = False
    recovery_options: List[RecoveryOption] = []
    disclaimer: str = (
        "All rates, returns, and projections are purely hypothetical mathematical illustrations. "
        "They do not represent forecasts, guaranteed returns, or personalized investment recommendations."
    )


class EventEvaluationRequest(BaseModel):
    goal_id: str
    event_type: Literal[
        "portfolio_drawdown",
        "funding_gap_drift",
        "emergency_reserve",
        "contribution_flow",
        "income_status",
    ]
    metric_value: float
    source: str = "simulated_feed"
    timestamp_iso: str


class EventEvaluationResponse(BaseModel):
    goal_id: str
    event_type: str
    freshness_valid: bool
    severity: Literal["Normal", "Attention", "Critical"]
    material_impact: bool
    message: str
    notification_dispatched: bool
    deduplicated: bool = False


class NotificationRecord(BaseModel):
    notification_id: str
    goal_id: str
    severity: Literal["Normal", "Attention", "Critical"]
    event_type: str
    message: str
    timestamp_iso: str
    acknowledged: bool = False


class ApprovalRequest(BaseModel):
    goal_id: str
    proposed_action_type: Literal["update_sip", "extend_horizon", "lower_target", "release_surplus"]
    proposed_value: float
    customer_decision: Literal["approved", "rejected", "deferred"]
    disclosure_acknowledged: bool


class ApprovalRecordSchema(BaseModel):
    approval_id: str
    goal_id: str
    proposed_action_type: Literal["update_sip", "extend_horizon", "lower_target", "release_surplus"]
    customer_decision: Literal["approved", "rejected", "deferred"]
    decision_timestamp_iso: str
    disclosure_acknowledged: bool
    plan_updated: bool = False
    notes: Optional[str] = None
