from typing import Dict, Any


def evaluate_portfolio_snapshot(
    current_savings_inr: float,
    liquid_cash_pct: float,
    short_term_debt_pct: float,
    hybrid_equity_pct: float,
    actual_equity_pct: float = 0.0,
) -> Dict[str, Any]:
    """Computes current portfolio valuation and allocation drift."""
    drift_pct = round(actual_equity_pct - hybrid_equity_pct, 2)
    return {
        "total_value_inr": round(current_savings_inr, 2),
        "target_equity_pct": hybrid_equity_pct,
        "actual_equity_pct": actual_equity_pct,
        "equity_drift_pct": drift_pct,
        "drift_alert": abs(drift_pct) > 5.0,
    }
