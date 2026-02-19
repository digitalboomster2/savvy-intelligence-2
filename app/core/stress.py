"""
Stress & Volatility Detection Engine (Layer 3 – Savvy Intelligence).

Pure logic: input dict → output dict. No FastAPI, no DB.
Detects: spending spike, consecutive deficit months, rapid savings drop.
"""

from __future__ import annotations

from typing import Any

from app.utils.metrics import mean


# Stress levels
LEVEL_LOW = "Low"
LEVEL_MODERATE = "Moderate"
LEVEL_HIGH = "High"

# Thresholds (deterministic)
SPENDING_SPIKE_RATIO = 1.30   # >30% above 3-month average
SAVINGS_DROP_RATIO = 0.85    # e.g. >15% drop in savings over short window
DEFICIT_MONTHS_FOR_STRESS = 2  # consecutive deficit months to count as trigger


def detect_stress(user_data: dict[str, Any]) -> dict[str, Any]:
    """
    Detect financial stress from spending spikes, deficits, and savings drops.

    Parameters
    ----------
    user_data : dict
        Must contain:
        - monthly_income: list of float (e.g. 6 months)
        - monthly_expenses: list of float
        - savings_balance: list of float

    Returns
    -------
    dict
        level: "Low" | "Moderate" | "High"
        triggers: list of trigger descriptions
        evidence: dict with numeric evidence for each check
    """
    income = user_data.get("monthly_income") or []
    expenses = user_data.get("monthly_expenses") or []
    savings = user_data.get("savings_balance") or []

    triggers: list[str] = []
    evidence: dict[str, Any] = {}

    if len(income) < 3 or len(expenses) < 3:
        return {
            "level": LEVEL_LOW,
            "triggers": [],
            "evidence": {"reason": "Insufficient history (need at least 3 months)."},
        }

    n = len(expenses)
    # 3-month average expense (excluding last month for baseline)
    recent_3_avg = mean(expenses[-4:-1]) if n >= 4 else mean(expenses[:-1])
    last_month_expense = expenses[-1]
    last_month_income = income[-1]

    # --- 1. Spending spike: last month > 30% above 3-month average ---
    spending_spike = False
    if recent_3_avg > 0 and last_month_expense >= recent_3_avg * SPENDING_SPIKE_RATIO:
        spending_spike = True
        pct = 100.0 * (last_month_expense / recent_3_avg - 1.0)
        triggers.append(f"Spending spike: last month {pct:.0f}% above 3-month average.")
        evidence["spending_spike"] = {
            "last_month_expense": round(last_month_expense, 2),
            "three_month_avg_expense": round(recent_3_avg, 2),
            "ratio": round(last_month_expense / recent_3_avg, 4),
        }
    else:
        evidence["spending_spike"] = {
            "last_month_expense": round(last_month_expense, 2),
            "three_month_avg_expense": round(recent_3_avg, 2),
            "ratio": round(last_month_expense / recent_3_avg, 4) if recent_3_avg else 0,
            "triggered": False,
        }

    # --- 2. Consecutive deficit months ---
    deficits = 0
    for i in range(n - 1, -1, -1):
        if income[i] < expenses[i]:
            deficits += 1
        else:
            break
    consecutive_deficit = deficits >= DEFICIT_MONTHS_FOR_STRESS
    if consecutive_deficit:
        triggers.append(f"Consecutive deficit months: {deficits} month(s) spending exceeded income.")
    evidence["consecutive_deficit_months"] = deficits
    evidence["deficit_triggered"] = consecutive_deficit

    # --- 3. Rapid savings drop (e.g. last month vs prior month, or last 2 vs previous 2) ---
    savings_drop = False
    if len(savings) >= 2 and savings[-2] > 0:
        ratio = savings[-1] / savings[-2]
        if ratio < SAVINGS_DROP_RATIO:
            savings_drop = True
            pct_drop = 100.0 * (1.0 - ratio)
            triggers.append(f"Rapid savings drop: {pct_drop:.0f}% decrease in latest month.")
        evidence["savings_drop"] = {
            "latest_savings": round(savings[-1], 2),
            "prior_savings": round(savings[-2], 2),
            "ratio": round(ratio, 4),
            "triggered": savings_drop,
        }
    else:
        evidence["savings_drop"] = {"triggered": False, "reason": "Insufficient savings history."}

    # --- Level: Low / Moderate / High ---
    trigger_count = sum([spending_spike, consecutive_deficit, savings_drop])
    if trigger_count >= 2:
        level = LEVEL_HIGH
    elif trigger_count == 1:
        level = LEVEL_MODERATE
    else:
        level = LEVEL_LOW

    return {
        "level": level,
        "triggers": triggers,
        "evidence": evidence,
    }
