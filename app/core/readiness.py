"""
Financial Readiness Engine (Layer 3 – Savvy Intelligence).

Pure logic: input dict → output dict. No FastAPI, no DB.
Deterministic metrics mapped to tiers: Stable, Transitional, Vulnerable.
"""

from __future__ import annotations

from typing import Any

from app.utils.metrics import mean, std


# Tier labels (deterministic mapping)
TIER_STABLE = "Stable"
TIER_TRANSITIONAL = "Transitional"
TIER_VULNERABLE = "Vulnerable"


def evaluate_readiness(user_data: dict[str, Any]) -> dict[str, Any]:
    """
    Evaluate financial readiness for a single user.

    Parameters
    ----------
    user_data : dict
        Must contain:
        - monthly_income: list of float (e.g. 6 months)
        - monthly_expenses: list of float
        - savings_balance: list of float (running balance per month)

    Returns
    -------
    dict
        tier: "Stable" | "Transitional" | "Vulnerable"
        confidence: float in [0, 1]
        metrics: dict with savings_ratio, income_stability, expense_volatility, cashflow_delta
    """
    income = user_data.get("monthly_income") or []
    expenses = user_data.get("monthly_expenses") or []
    savings = user_data.get("savings_balance") or []

    if not income or not expenses or len(income) != len(expenses):
        return {
            "tier": TIER_VULNERABLE,
            "confidence": 0.0,
            "metrics": {},
            "evidence": ["Insufficient or mismatched income/expense history."],
        }

    n = len(income)
    avg_income = mean(income)
    avg_expense = mean(expenses)

    # savings_ratio = latest_savings / average_expense (months of runway)
    latest_savings = float(savings[-1]) if savings else 0.0
    if avg_expense > 0:
        savings_ratio = latest_savings / avg_expense
    else:
        savings_ratio = float("inf") if latest_savings > 0 else 0.0

    # income_stability = std(income) / mean(income) (lower is more stable)
    if avg_income > 0:
        income_stability = std(income) / avg_income
    else:
        income_stability = 1.0

    # expense_volatility = std(expenses) (absolute volatility)
    expense_volatility = std(expenses)

    # cashflow_delta = last_month_income - last_month_expense
    cashflow_delta = income[-1] - expenses[-1]

    metrics = {
        "savings_ratio": round(savings_ratio, 4),
        "income_stability": round(income_stability, 4),
        "expense_volatility": round(expense_volatility, 2),
        "cashflow_delta": round(cashflow_delta, 2),
    }

    tier, confidence, evidence = _map_to_tier(
        savings_ratio=savings_ratio,
        income_stability=income_stability,
        expense_volatility=expense_volatility,
        cashflow_delta=cashflow_delta,
        avg_expense=avg_expense,
        n=n,
    )

    return {
        "tier": tier,
        "confidence": round(confidence, 4),
        "metrics": metrics,
        "evidence": evidence,
    }


def _map_to_tier(
    savings_ratio: float,
    income_stability: float,
    expense_volatility: float,
    cashflow_delta: float,
    avg_expense: float,
    n: int,
) -> tuple[str, float, list[str]]:
    """
    Map metrics to Stable / Transitional / Vulnerable with evidence.
    Deterministic rules; no ML.
    """
    evidence: list[str] = []

    # Cap savings_ratio for scoring (e.g. 12 months runway = very stable)
    effective_ratio = min(savings_ratio, 24.0) if savings_ratio == savings_ratio else 0.0

    # Positive signals
    if savings_ratio >= 3.0:
        evidence.append(f"Savings buffer is {savings_ratio:.1f}x average monthly expenses.")
    elif savings_ratio >= 1.0:
        evidence.append(f"Savings buffer is {savings_ratio:.1f}x average monthly expenses.")
    else:
        evidence.append(f"Savings buffer ({savings_ratio:.2f}x expenses) is below one month of expenses.")

    if income_stability <= 0.15:
        evidence.append("Income is relatively stable (low variation).")
    elif income_stability <= 0.30:
        evidence.append("Income shows moderate variation.")
    else:
        evidence.append("Income is volatile (high variation).")

    if cashflow_delta > 0:
        evidence.append(f"Last month cashflow positive (delta {cashflow_delta:.0f}).")
    else:
        evidence.append(f"Last month cashflow negative (delta {cashflow_delta:.0f}).")

    # Tier logic: vulnerable if weak on multiple fronts
    vulnerable_signals = 0
    if savings_ratio < 1.0:
        vulnerable_signals += 1
    if income_stability > 0.25:
        vulnerable_signals += 1
    if cashflow_delta < -0.1 * (avg_expense or 1):
        vulnerable_signals += 1

    stable_signals = 0
    if savings_ratio >= 3.0:
        stable_signals += 1
    if income_stability <= 0.15:
        stable_signals += 1
    if cashflow_delta > 0:
        stable_signals += 1

    if vulnerable_signals >= 2:
        tier = TIER_VULNERABLE
        confidence = max(0.3, 0.9 - 0.2 * vulnerable_signals)
    elif stable_signals >= 2 and vulnerable_signals == 0:
        tier = TIER_STABLE
        confidence = min(0.95, 0.5 + 0.15 * stable_signals)
    else:
        tier = TIER_TRANSITIONAL
        confidence = 0.6

    return tier, confidence, evidence
