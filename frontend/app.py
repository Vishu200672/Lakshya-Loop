import sys
from pathlib import Path

import streamlit as st
import plotly.graph_objects as go

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.engines.goal_engine import evaluate_goal_projection
from backend.engines.cashflow_engine import evaluate_cashflow_resilience
from backend.engines.adaptive_reserve_engine import calculate_adaptive_reserve
from backend.engines.allocation_engine import evaluate_allocation_constraints
from backend.engines.stress_test_engine import run_stress_simulation
from backend.ai.goal_extractor import extract_goal_from_text
from backend.ai.explanation_engine import explain_projection_plain_language
from backend.approvals.approval_manager import ApprovalManager

st.set_page_config(
    page_title="LakshyaLoop — Smart Goal & SIP Monitor",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Parsewave-inspired Matte Black & Acid-Lime Terminal UI
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .stApp {
        background-color: #0A0A0A;
        color: #E5E5E5;
    }
    header[data-testid="stHeader"] {
        background: transparent;
    }
    .pw-nav {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 12px 0 22px 0;
        border-bottom: 1px solid #1F1F1F;
        margin-bottom: 24px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.85rem;
    }
    .pw-brand {
        font-weight: 700;
        color: #FFFFFF;
        letter-spacing: 0.04em;
    }
    .pw-pill {
        color: #A3E635;
        border: 1px solid #2A3318;
        background: #141A0B;
        padding: 4px 12px;
        border-radius: 4px;
        font-size: 0.78rem;
    }
    .pw-hero {
        display: grid;
        grid-template-columns: 1.3fr 1fr;
        gap: 32px;
        margin-bottom: 26px;
        align-items: center;
    }
    .pw-h1 {
        font-size: 2.15rem;
        font-weight: 700;
        line-height: 1.15;
        letter-spacing: -0.03em;
        color: #FFFFFF;
        margin: 0;
    }
    .pw-sub {
        font-size: 0.95rem;
        color: #A3A3A3;
        line-height: 1.5;
    }
    .pw-kpi-big {
        font-family: 'JetBrains Mono', monospace;
        font-size: 2.0rem;
        font-weight: 700;
        color: #A3E635;
        letter-spacing: -0.02em;
    }
    .pw-kpi-sub {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        color: #737373;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }
    div[data-testid="stMetric"] {
        background-color: #111111;
        border: 1px solid #222222;
        padding: 16px;
        border-radius: 8px;
    }
    button[data-baseweb="tab"] {
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 0.82rem !important;
        text-transform: uppercase !important;
        background-color: transparent !important;
        color: #737373 !important;
        border: 1px solid #222222 !important;
        border-radius: 4px !important;
        padding: 6px 14px !important;
        margin-right: 8px !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        background-color: #1A220D !important;
        color: #A3E635 !important;
        border-color: #A3E635 !important;
    }
    .stButton > button {
        background-color: #A3E635;
        color: #0A0A0A;
        font-family: 'JetBrains Mono', monospace;
        font-weight: 700;
        border: none;
        border-radius: 4px;
        padding: 8px 18px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "approval_mgr" not in st.session_state:
    st.session_state.approval_mgr = ApprovalManager()
if "logged_in" not in st.session_state:
    st.session_state.logged_in = True
if "user_name" not in st.session_state:
    st.session_state.user_name = "Vishvam"

# Initialize default state for inputs so Tab 2 updates Tab 1 seamlessly
defaults = {
    "nl_prompt": "Executive certification ₹1,20,000 in 24 months",
    "current_cost": 120000.0,
    "horizon_months": 24,
    "current_savings": 40000.0,
    "monthly_sip": 3500.0,
    "inflation_pct": 5.0,
    "return_pct": 6.6,
    "monthly_income": 45000.0,
    "essential_exp": 15000.0,
    "coverage_target": 6.0,
    "reserve_balance": 95000.0,
    "min_retain": 75000.0,
    "income_stability": "fixed_salaried",
    "risk_comfort": "moderate",
    "liquidity_priority": "strict_deadline",
    "market_shift_pct": -4.5,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# Top Nav + Editorial Hero
st.markdown(
    """
    <div class="pw-nav">
        <div class="pw-brand">/lakshyaloop/</div>
        <div style="color:#737373;">GOAL PLAN &nbsp;—&nbsp; SIP MONITOR &nbsp;—&nbsp; SHOCK SIMULATOR</div>
    </div>
    <div class="pw-hero">
        <div class="pw-h1">We monitor your goal & SIPs so you stay on track.</div>
        <div class="pw-sub">AI watches goal prices and market moves every day, calculates exact rupee impact, and lets you approve every change.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

if not st.session_state.logged_in:
    st.warning("You are currently logged out.")
    if st.button("Log Back In"):
        st.session_state.logged_in = True
        st.rerun()
    st.stop()

tab_dash, tab_inputs, tab_profile = st.tabs(["Dashboard", "My Goals & Inputs", "Profile & Helpline"])

# ---------------- TAB 2: MY GOALS & INPUTS ----------------
with tab_inputs:
    st.subheader("Set Your Goal, Income & Safety Net")
    st.caption("Any changes you make here automatically update your Dashboard.")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**1. Your Goal**")
        st.session_state.nl_prompt = st.text_input("What are you saving for?", st.session_state.nl_prompt)
        if st.button("Fill From My Goal"):
            extracted = extract_goal_from_text(st.session_state.nl_prompt)
            st.session_state.current_cost = float(extracted["current_cost_inr"])
            st.session_state.horizon_months = int(extracted["horizon_months"])
            st.success(f"Filled: ₹{extracted['current_cost_inr']:,.0f} in {extracted['horizon_months']} months.")

        st.session_state.current_cost = st.number_input("Today's Goal Cost (₹)", min_value=1000.0, value=float(st.session_state.current_cost), step=5000.0)
        st.session_state.horizon_months = st.slider("Months Until Goal Date", 6, 36, int(st.session_state.horizon_months))
        st.session_state.current_savings = st.number_input("Already Saved for Goal (₹)", min_value=0.0, value=float(st.session_state.current_savings), step=5000.0)
        st.session_state.monthly_sip = st.number_input("Monthly SIP Saving (₹)", min_value=0.0, value=float(st.session_state.monthly_sip), step=500.0)
        st.session_state.inflation_pct = st.slider("Expected Price Rise / Year (%)", 0.0, 15.0, float(st.session_state.inflation_pct), 0.5)
        st.session_state.return_pct = st.slider("Expected Yearly Return (%)", 0.0, 15.0, float(st.session_state.return_pct), 0.2)

    with col2:
        st.markdown("**2. Income, Safety Net & Market**")
        st.session_state.monthly_income = st.number_input("Monthly Take-Home Income (₹)", min_value=0.0, value=float(st.session_state.monthly_income), step=2500.0)
        st.session_state.essential_exp = st.number_input("Must-Pay Monthly Bills (₹)", min_value=1000.0, value=float(st.session_state.essential_exp), step=1000.0)
        st.session_state.coverage_target = st.slider("Emergency Fund Target (Months)", 1.0, 12.0, float(st.session_state.coverage_target), 0.5)
        st.session_state.reserve_balance = st.number_input("Current Emergency Savings (₹)", min_value=0.0, value=float(st.session_state.reserve_balance), step=5000.0)
        st.session_state.min_retain = st.number_input("Minimum Emergency Money to Keep (₹)", min_value=0.0, value=float(st.session_state.min_retain), step=5000.0)
        st.session_state.market_shift_pct = st.slider("Simulated Market Move (%)", -25.0, 25.0, float(st.session_state.market_shift_pct), 0.5)

# Read current values
current_cost = st.session_state.current_cost
horizon_months = st.session_state.horizon_months
current_savings = st.session_state.current_savings
monthly_sip = st.session_state.monthly_sip
inflation_rate = st.session_state.inflation_pct / 100.0
return_rate = st.session_state.return_pct / 100.0
monthly_income = st.session_state.monthly_income
essential_exp = st.session_state.essential_exp
coverage_target = st.session_state.coverage_target
reserve_balance = st.session_state.reserve_balance
min_retain = st.session_state.min_retain
market_shift_pct = st.session_state.market_shift_pct

# Apply market shift to starting position so the growth chart & projections react live
effective_savings = max(0.0, current_savings * (1.0 + market_shift_pct / 100.0))

proj = evaluate_goal_projection(
    goal_id="G-101",
    current_cost_inr=current_cost,
    horizon_months=horizon_months,
    current_savings_inr=effective_savings,
    monthly_contribution_inr=monthly_sip,
    assumed_inflation_rate=inflation_rate,
    illustrative_return_rate=return_rate,
    include_schedule=True,
)
reserve = calculate_adaptive_reserve(essential_exp, coverage_target, reserve_balance, min_retain)
cashflow = evaluate_cashflow_resilience(monthly_sip, proj["required_monthly_contribution_inr"], essential_exp, monthly_income)
feasibility_ratio = proj["total_projected_value_inr"] / proj["future_goal_target_inr"]
alloc = evaluate_allocation_constraints(
    horizon_months=horizon_months,
    funding_feasibility_ratio=feasibility_ratio,
    current_savings_inr=effective_savings,
    future_goal_target_inr=proj["future_goal_target_inr"],
    monthly_contribution_inr=monthly_sip,
    essential_monthly_expenses_inr=essential_exp,
    risk_comfort=st.session_state.risk_comfort,
    income_stability=st.session_state.income_stability,
    reserve_coverage_months=reserve["coverage_months"],
    liquidity_priority=st.session_state.liquidity_priority,
)

# ---------------- TAB 1: DASHBOARD ----------------
with tab_dash:
    if market_shift_pct < -10.0:
        st.markdown(
            f"<div class='alert-down'><b>CRITICAL ALERT (Pakka Pulse AI):</b> Your goal investments are down "
            f"<b>{market_shift_pct:.1f}%</b>. See the AI Recommendation below.</div>",
            unsafe_allow_html=True,
        )
    elif market_shift_pct < -3.0:
        st.markdown(
            f"<div class='alert-warn'><b>ATTENTION (Pakka Pulse AI):</b> Market dipped <b>{market_shift_pct:.1f}%</b>. "
            f"AI is tracking your goal price (₹{proj['future_goal_target_inr']:,.0f}) and recommends a small adjustment below.</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"<div class='alert-up'><b>ON TRACK (Pakka Pulse AI):</b> Goal prices and your SIPs are within normal range "
            f"({market_shift_pct:+.1f}%).</div>",
            unsafe_allow_html=True,
        )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Goal Cost at Target Date", f"₹{proj['future_goal_target_inr']:,.0f}", delta=f"+{inflation_rate*100:.1f}%/yr price rise")
    c2.metric("Projected Savings", f"₹{proj['total_projected_value_inr']:,.0f}", delta=f"Start: ₹{effective_savings:,.0f}")
    gap = proj["funding_gap_inr"]
    c3.metric("Shortfall / (Buffer)", f"₹{abs(gap):,.0f}", delta="Shortfall" if gap > 0 else "On Track Buffer", delta_color="inverse")
    c4.metric("Income & Safety Net", f"₹{cashflow['disposable_surplus_inr']:,.0f}/mo free", delta=f"{reserve['coverage_months']} mos emergency fund")

    # Market Pulse Timeline (1 Week Ago -> Yesterday -> Today -> 1-Week Outlook)
    st.subheader("Market Pulse Timeline (How Market Moves Affect Your Goal)")
    m1, m2, m3, m4 = st.columns(4)
    week_ago_pct = round(market_shift_pct + 2.8, 1)
    yest_pct = round(market_shift_pct + 1.1, 1)
    m1.metric("1 Week Ago", f"{week_ago_pct:+.1f}%", delta=f"₹{current_savings * (week_ago_pct/100):+,.0f} impact")
    m2.metric("Yesterday", f"{yest_pct:+.1f}%", delta=f"₹{current_savings * (yest_pct/100):+,.0f} impact")
    m3.metric("Today (Live)", f"{market_shift_pct:+.1f}%", delta=f"₹{current_savings * (market_shift_pct/100):+,.0f} impact")
    m4.metric("1-Week Outlook", "±2.0% Range", delta="Conservative (no rebound assumed)", delta_color="off")

    # Holdings Table + Pie Chart
    col_left, col_right = st.columns([1.2, 1])
    with col_left:
        st.subheader("Where Your Money Is Invested (SIPs & Mutual Funds)")
        liq_amt = effective_savings * (alloc["liquid_cash_pct"] / 100.0)
        debt_amt = effective_savings * (alloc["short_term_debt_pct"] / 100.0)
        eq_amt = effective_savings * (alloc["hybrid_equity_pct"] / 100.0)

        liq_ret = 6.2
        debt_ret = 7.1 + (market_shift_pct * 0.1)
        eq_ret = 11.5 + market_shift_pct

        holdings = [
            {
                "Fund / SIP Name": "HDFC Liquid Fund - Direct Growth",
                "Share": f"{alloc['liquid_cash_pct']}%",
                "Invested (₹)": f"₹{liq_amt:,.0f}",
                "Current Value (₹)": f"₹{liq_amt * (1 + liq_ret/100):,.0f}",
                "Return": f"+{liq_ret:.1f}% (Up)",
            },
            {
                "Fund / SIP Name": "ICICI Pru Short Term Debt - Direct",
                "Share": f"{alloc['short_term_debt_pct']}%",
                "Invested (₹)": f"₹{debt_amt:,.0f}",
                "Current Value (₹)": f"₹{debt_amt * (1 + debt_ret/100):,.0f}",
                "Return": f"{debt_ret:+.1f}% ({'Up' if debt_ret >= 0 else 'Down'})",
            },
            {
                "Fund / SIP Name": "UTI Nifty 50 Index Fund - Direct",
                "Share": f"{alloc['hybrid_equity_pct']}%",
                "Invested (₹)": f"₹{eq_amt:,.0f}",
                "Current Value (₹)": f"₹{eq_amt * (1 + eq_ret/100):,.0f}",
                "Return": f"{eq_ret:+.1f}% ({'Up' if eq_ret >= 0 else 'Down'})",
            },
        ]
        st.dataframe(holdings, use_container_width=True, hide_index=True)
        st.caption(explain_projection_plain_language(proj))

    with col_right:
        st.subheader("Investment Mix (%)")
        pie_fig = go.Figure(
            data=[
                go.Pie(
                    labels=["Instant Cash (Liquid)", "Low-Risk Debt", "Growth SIP (Equity)"],
                    values=[alloc["liquid_cash_pct"], alloc["short_term_debt_pct"], alloc["hybrid_equity_pct"]],
                    hole=0.45,
                    marker=dict(colors=["#3B82F6", "#10B981", "#F59E0B"]),
                )
            ]
        )
        pie_fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#131A2A",
            margin=dict(l=10, r=10, t=10, b=10),
            height=260,
        )
        st.plotly_chart(pie_fig, use_container_width=True)

    # Month-by-Month Growth Chart (reacts to effective_savings start position)
    st.subheader("Growth Trajectory")
    sched = proj["schedule"]
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=[s["month"] for s in sched],
            y=[s["closing_balance_inr"] for s in sched],
            mode="lines",
            fill="tozeroy",
            fillcolor="rgba(16, 185, 129, 0.12)",
            name="Projected Savings (₹)",
            line=dict(color="#10B981", width=3, shape="spline"),
        )
    )
    fig.add_hline(y=proj["future_goal_target_inr"], line_dash="dash", line_color="#F59E0B", annotation_text="Goal Target")
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#131A2A",
        plot_bgcolor="#131A2A",
        margin=dict(l=20, r=20, t=20, b=20),
        height=280,
        xaxis_title="Month",
        yaxis_title="Amount (₹)",
    )
    st.plotly_chart(fig, use_container_width=True)

    # Smart Recommendation & Approval
    st.subheader("AI Recommendation & Your Approval")
    twin_state = {
        "goal_id": "G-101",
        "current_cost_inr": current_cost,
        "horizon_months": horizon_months,
        "current_savings_inr": effective_savings,
        "monthly_contribution_inr": monthly_sip,
        "assumed_inflation_rate": inflation_rate,
        "illustrative_return_rate": return_rate,
        "releasable_surplus_inr": reserve["releasable_surplus_inr"],
    }
    sim = run_stress_simulation(twin_state, "market_decline" if market_shift_pct < 0 else "market_rally", abs(market_shift_pct) / 100.0)

    rec_col, app_col = st.columns([1.2, 1])
    with rec_col:
        if sim["recovery_options"]:
            st.write("Recommended ways to stay on track:")
            for opt in sim["recovery_options"]:
                st.write(f"- **{opt['title']}** → `{opt['proposed_value']} {opt['unit']}` — _{opt['trade_off_disclosure']}_")
        else:
            st.success("Your plan is healthy! Keep your current SIPs running.")

    with app_col:
        action_type = st.selectbox(
            "Choose Action to Approve",
            ["update_sip", "extend_horizon", "lower_target", "release_surplus"],
            format_func=lambda x: {
                "update_sip": "Update Monthly SIP",
                "extend_horizon": "Extend Goal Date",
                "lower_target": "Lower Goal Cost",
                "release_surplus": "Use Extra Emergency Money",
            }[x],
        )
        decision = st.radio(
            "Your Decision",
            ["approved", "rejected", "deferred"],
            horizontal=True,
            format_func=lambda x: {"approved": "Approve", "rejected": "Reject", "deferred": "Later"}[x],
        )
        ack = st.checkbox("I understand returns are not guaranteed.")
        if st.button("Confirm Decision"):
            if decision == "approved" and not ack:
                st.error("Please tick the checkbox to confirm.")
            else:
                rec = st.session_state.approval_mgr.record_decision("G-101", action_type, decision, ack)
                st.success(f"Saved ({rec['approval_id']}) — Plan Updated: {'Yes' if rec['plan_updated'] else 'No'}")

# ---------------- TAB 3: PROFILE & HELPLINE ----------------
with tab_profile:
    p_col, h_col = st.columns(2)
    with p_col:
        st.subheader("Your Profile & Activity")
        st.write(f"**Name:** {st.session_state.user_name}")
        st.write(f"**Active Goal:** {st.session_state.nl_prompt}")
        logs = st.session_state.approval_mgr.get_audit_log("G-101")
        st.write(f"**Total Decisions Recorded:** {len(logs)}")
        if logs:
            st.json(logs)
        if st.button("Log Out"):
            st.session_state.logged_in = False
            st.rerun()

    with h_col:
        st.subheader("Helpline & Support")
        st.write("Need help understanding your goal plan or SIPs?")
        st.write("- **24/7 Customer Helpline:** `1800-000-LAKSHYA` (Toll-Free)")
        st.write("- **Email Support:** `support@lakshyaloop.example`")
        st.write("- **Disclaimer:** Prototype decision-support tool; not regulated financial advice.")
