"""
Explainable Advisory Layer (Layer 3 – Savvy Intelligence).

Combines outputs from readiness, stress, and fraud engines into a
structured, human-readable narrative. Every tier/flag is traceable to metrics.
"""

from __future__ import annotations

from typing import Any


def build_explanation(
    readiness: dict[str, Any],
    stress: dict[str, Any],
    fraud: dict[str, Any],
) -> dict[str, Any]:
    """
    Generate a structured narrative from the three engine outputs.

    Parameters
    ----------
    readiness : dict
        Output from evaluate_readiness (tier, confidence, metrics, evidence).
    stress : dict
        Output from detect_stress (level, triggers, evidence).
    fraud : dict
        Output from detect_fraud (risk_level, deviation_score, evidence).

    Returns
    -------
    dict
        summary: short one-line summary
        narrative: full paragraph explanation
        sections: readiness_summary, stress_summary, fraud_summary
        traceability: key metrics that drove the outcome
    """
    sections = {
        "readiness_summary": _readiness_summary(readiness),
        "stress_summary": _stress_summary(stress),
        "fraud_summary": _fraud_summary(fraud),
    }

    narrative_parts = [
        sections["readiness_summary"],
        sections["stress_summary"],
        sections["fraud_summary"],
    ]
    narrative = " ".join(narrative_parts)

    summary = _one_line_summary(readiness, stress, fraud)
    traceability = _traceability(readiness, stress, fraud)

    return {
        "summary": summary,
        "narrative": narrative,
        "sections": sections,
        "traceability": traceability,
    }


def _readiness_summary(r: dict[str, Any]) -> str:
    tier = r.get("tier", "Unknown")
    confidence = r.get("confidence", 0)
    metrics = r.get("metrics") or {}
    evidence = r.get("evidence") or []
    parts = [f"Financial readiness is assessed as {tier} (confidence {confidence:.0%})."]
    if metrics:
        sr = metrics.get("savings_ratio")
        if sr is not None:
            parts.append(f"Savings ratio (buffer vs expenses) is {sr:.2f}.")
        cf = metrics.get("cashflow_delta")
        if cf is not None:
            parts.append(f"Latest cashflow delta is {cf:,.0f}.")
    if evidence:
        parts.append(" ".join(evidence[:2]))
    return " ".join(parts)


def _stress_summary(s: dict[str, Any]) -> str:
    level = s.get("level", "Unknown")
    triggers = s.get("triggers") or []
    parts = [f"Stress level is {level}."]
    if triggers:
        parts.append("Triggers: " + "; ".join(triggers))
    else:
        parts.append("No stress triggers detected.")
    return " ".join(parts)


def _fraud_summary(f: dict[str, Any]) -> str:
    risk = f.get("risk_level", "Unknown")
    score = f.get("deviation_score", 0)
    evidence = f.get("evidence") or {}
    parts = [f"Anomaly risk is {risk} (deviation score {score:.2f})."]
    if evidence.get("amount_anomaly_count", 0) > 0:
        parts.append(f"{evidence['amount_anomaly_count']} transaction(s) exceeded 3x average amount.")
    if evidence.get("velocity_spike"):
        parts.append("Transaction count is above 2x normal baseline (velocity spike).")
    return " ".join(parts)


def _one_line_summary(
    readiness: dict[str, Any],
    stress: dict[str, Any],
    fraud: dict[str, Any],
) -> str:
    tier = readiness.get("tier", "Unknown")
    level = stress.get("level", "Unknown")
    risk = fraud.get("risk_level", "Unknown")
    return f"Readiness: {tier} | Stress: {level} | Anomaly risk: {risk}"


def _traceability(
    readiness: dict[str, Any],
    stress: dict[str, Any],
    fraud: dict[str, Any],
) -> dict[str, Any]:
    """Key metrics that drove the outcome, for auditability."""
    return {
        "readiness": {
            "tier": readiness.get("tier"),
            "metrics": readiness.get("metrics"),
            "evidence_snippets": (readiness.get("evidence") or [])[:3],
        },
        "stress": {
            "level": stress.get("level"),
            "triggers": stress.get("triggers"),
            "evidence_keys": list((stress.get("evidence") or {}).keys()),
        },
        "fraud": {
            "risk_level": fraud.get("risk_level"),
            "deviation_score": fraud.get("deviation_score"),
            "evidence_keys": list((fraud.get("evidence") or {}).keys()),
        },
    }
