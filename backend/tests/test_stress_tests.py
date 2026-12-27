from fastapi.testclient import TestClient
from backend.main import app, GOALS_DB
from backend.engines.stress_test_engine import run_stress_simulation

client = TestClient(app)


def test_tc05_twin_isolation():
    """TC-05: Run -15% shock on active goal G-101; live G-101 DB balance unchanged."""
    original_savings = GOALS_DB["G-101"]["current_savings_inr"]
    res = run_stress_simulation(
        twin_state=GOALS_DB["G-101"],
        scenario_type="market_decline",
        magnitude=0.15,
    )
    assert res["live_plan_modified"] is False
    assert res["delta_fv_inr"] < 0
    assert GOALS_DB["G-101"]["current_savings_inr"] == original_savings


def test_tc06_rejected_consent():
    """TC-06: Customer submits rejected decision -> audit log recorded, active plan unmodified."""
    original_sip = GOALS_DB["G-101"]["monthly_contribution_inr"]
    resp = client.post(
        "/approvals",
        json={
            "goal_id": "G-101",
            "proposed_action_type": "update_sip",
            "proposed_value": 5000.0,
            "customer_decision": "rejected",
            "disclosure_acknowledged": True,
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["customer_decision"] == "rejected"
    assert data["plan_updated"] is False
    assert GOALS_DB["G-101"]["monthly_contribution_inr"] == original_sip
