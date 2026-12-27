from typing import Literal


Severity = Literal["Normal", "Attention", "Critical"]


def classify_event_severity(
    event_type: str,
    metric_value: float,
    horizon_months: int = 24,
) -> Severity:
    """Appendix C: Pakka Pulse Severity Classification Matrix."""
    if event_type == "portfolio_drawdown":
        drop = abs(metric_value)
        if drop > 10.0 or (drop > 3.0 and horizon_months <= 6):
            return "Critical"
        if drop > 3.0:
            return "Attention"
        return "Normal"

    if event_type == "funding_gap_drift":
        if metric_value > 10.0:
            return "Critical"
        if metric_value > 2.0:
            return "Attention"
        return "Normal"

    if event_type == "emergency_reserve":
        if metric_value < 60.0:
            return "Critical"
        if metric_value < 100.0:
            return "Attention"
        return "Normal"

    if event_type == "contribution_flow":
        if metric_value >= 2:
            return "Critical"
        if metric_value >= 1:
            return "Attention"
        return "Normal"

    if event_type == "income_status":
        if metric_value >= 100.0:  # 100% temporary loss
            return "Critical"
        if metric_value > 15.0:
            return "Attention"
        return "Normal"

    return "Normal"
