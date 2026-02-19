"""
Intelligence Core runner – single entrypoint for Layer 3.

Takes structured user financial data (dict), runs all engines, returns:
  { readiness, stress, fraud, explanation }

Pure logic; no FastAPI, no DB. Input dict → Output dict.
"""

from __future__ import annotations

from typing import Any

from app.core.explain import build_explanation
from app.core.fraud import detect_fraud
from app.core.readiness import evaluate_readiness
from app.core.stress import detect_stress


def run_intelligence(user_data: dict[str, Any]) -> dict[str, Any]:
    """
    Run the full Intelligence Core on a single user's financial data.

    Parameters
    ----------
    user_data : dict
        Structured user financial data, e.g.:
        - monthly_income: list[float]
        - monthly_expenses: list[float]
        - savings_balance: list[float]
        - transactions_last_30_days: list[float]

    Returns
    -------
    dict
        readiness: output from evaluate_readiness
        stress: output from detect_stress
        fraud: output from detect_fraud
        explanation: output from build_explanation
    """
    readiness = evaluate_readiness(user_data)
    stress = detect_stress(user_data)
    fraud = detect_fraud(user_data)
    explanation = build_explanation(readiness, stress, fraud)

    return {
        "readiness": readiness,
        "stress": stress,
        "fraud": fraud,
        "explanation": explanation,
    }
