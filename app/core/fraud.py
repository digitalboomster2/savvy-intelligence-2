"""
Fraud Detection Engine – basic anomaly detection (Layer 3 – Savvy Intelligence).

Pure logic: input dict → output dict. No FastAPI, no DB.
Deterministic: transaction amount outlier, transaction velocity spike.
"""

from __future__ import annotations

from typing import Any

from app.models.constants import (
    FRAUD_AMOUNT_MULTIPLIER,
    FRAUD_BASELINE_TRANSACTION_COUNT,
    FRAUD_VELOCITY_MULTIPLIER,
)
from app.utils.metrics import mean


RISK_LOW = "Low"
RISK_MEDIUM = "Medium"
RISK_HIGH = "High"


def detect_fraud(user_data: dict[str, Any]) -> dict[str, Any]:
    """
    Basic anomaly detection on 30-day transactions.

    - Transaction > 3x average transaction amount → amount anomaly.
    - Transaction count > 2x normal baseline → velocity spike.

    Parameters
    ----------
    user_data : dict
        Must contain:
        - transactions_last_30_days: list of float (amounts)

    Returns
    -------
    dict
        risk_level: "Low" | "Medium" | "High"
        deviation_score: float (0..1 scale)
        evidence: dict with anomaly details
    """
    transactions = user_data.get("transactions_last_30_days") or []

    evidence: dict[str, Any] = {}
    deviation_score = 0.0

    if not transactions:
        return {
            "risk_level": RISK_LOW,
            "deviation_score": 0.0,
            "evidence": {"reason": "No transaction data."},
        }

    count = len(transactions)
    avg_amount = mean(transactions)

    # --- Amount anomaly: any single tx > 3x avg ---
    amount_anomalies: list[float] = []
    if avg_amount > 0:
        threshold = avg_amount * FRAUD_AMOUNT_MULTIPLIER
        for t in transactions:
            if t >= threshold:
                amount_anomalies.append(round(t, 2))
    evidence["avg_transaction"] = round(avg_amount, 2)
    evidence["amount_threshold_3x_avg"] = round(avg_amount * FRAUD_AMOUNT_MULTIPLIER, 2)
    evidence["amount_anomalies"] = amount_anomalies
    evidence["amount_anomaly_count"] = len(amount_anomalies)

    # --- Velocity: count > 2x baseline ---
    baseline = FRAUD_BASELINE_TRANSACTION_COUNT
    velocity_threshold = baseline * FRAUD_VELOCITY_MULTIPLIER
    velocity_spike = count >= velocity_threshold
    evidence["transaction_count"] = count
    evidence["velocity_baseline"] = baseline
    evidence["velocity_threshold_2x"] = velocity_threshold
    evidence["velocity_spike"] = velocity_spike

    # --- Deviation score: 0..1 from number and severity of signals ---
    if amount_anomalies:
        # Severity: how many times over threshold (capped)
        max_tx = max(transactions)
        ratio = max_tx / avg_amount if avg_amount else 0
        deviation_score = min(1.0, 0.3 + 0.4 * (min(ratio / 5.0, 1.0)) + 0.2 * min(len(amount_anomalies), 3) / 3.0)
    if velocity_spike:
        excess_ratio = count / velocity_threshold if velocity_threshold else 0
        deviation_score = min(1.0, deviation_score + 0.3 * min(excess_ratio - 1.0, 1.0))
    deviation_score = round(deviation_score, 4)

    # --- Risk level ---
    if deviation_score >= 0.6 or (len(amount_anomalies) >= 2 and velocity_spike):
        risk_level = RISK_HIGH
    elif deviation_score >= 0.3 or len(amount_anomalies) >= 1 or velocity_spike:
        risk_level = RISK_MEDIUM
    else:
        risk_level = RISK_LOW

    return {
        "risk_level": risk_level,
        "deviation_score": deviation_score,
        "evidence": evidence,
    }
