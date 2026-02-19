"""
Lab: ML readiness classifier (rule vs model, explainable).
Trains on synthetic data with rule-based labels; returns tier + feature importance.
"""

from __future__ import annotations

from typing import Any

# Feature order for the model
FEATURE_NAMES = ["savings_ratio", "income_stability", "expense_volatility", "cashflow_delta"]
TIER_ORDER = ["Stable", "Transitional", "Vulnerable"]

_model_cache: dict[str, Any] = {}  # model, scaler, tier_order


def _get_features_from_result(metrics: dict[str, Any]) -> list[float]:
    """Build 4-d feature vector from readiness metrics. NaNs -> 0."""
    import math
    out = []
    for name in FEATURE_NAMES:
        v = metrics.get(name)
        if v is None or (isinstance(v, float) and math.isnan(v)):
            out.append(0.0)
        else:
            out.append(float(v))
    return out


def _train_model(n_samples: int = 150):
    """Train LogisticRegression on synthetic data; labels = rule-based tier. Cache result."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.preprocessing import StandardScaler

    from app.core.run_intelligence import run_intelligence
    from app.data.data_generator import generate_dataset

    users = generate_dataset(n_samples)
    X = []
    y = []
    for u in users:
        result = run_intelligence(u)
        r = result.get("readiness") or {}
        metrics = r.get("metrics") or {}
        tier = r.get("tier") or "Vulnerable"
        X.append(_get_features_from_result(metrics))
        y.append(TIER_ORDER.index(tier) if tier in TIER_ORDER else 2)

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    model = LogisticRegression(max_iter=500, random_state=42)
    model.fit(X_scaled, y)
    _model_cache["model"] = model
    _model_cache["scaler"] = scaler
    _model_cache["tier_order"] = TIER_ORDER


def predict_readiness(user_data: dict[str, Any], run_rule: bool = True) -> dict[str, Any]:
    """
    Get rule-based tier and (if available) ML model tier + feature importance.

    - If run_rule: run full intelligence to get rule_tier and metrics.
    - Train model on first call (cached), then predict from same 4 features.
    """
    from app.core.run_intelligence import run_intelligence

    rule_tier = None
    metrics = {}
    if run_rule:
        result = run_intelligence(user_data)
        r = result.get("readiness") or {}
        rule_tier = r.get("tier")
        metrics = r.get("metrics") or {}

    try:
        if not _model_cache:
            _train_model()
        model = _model_cache["model"]
        scaler = _model_cache["scaler"]
        tier_order = _model_cache["tier_order"]
    except Exception:
        return {
            "rule_tier": rule_tier,
            "model_tier": None,
            "model_confidence": None,
            "feature_importance": None,
            "error": "Model not available (install scikit-learn).",
        }

    vec = _get_features_from_result(metrics)
    X = scaler.transform([vec])
    pred = int(model.predict(X)[0])
    proba = model.predict_proba(X)[0]
    model_tier = tier_order[pred]
    model_confidence = float(proba[pred])

    # LogisticRegression.coef_: one row per class, one col per feature. Use abs for importance.
    coef = model.coef_[pred]
    feature_importance = {FEATURE_NAMES[i]: round(float(coef[i]), 4) for i in range(len(FEATURE_NAMES))}

    return {
        "rule_tier": rule_tier,
        "model_tier": model_tier,
        "model_confidence": round(model_confidence, 4),
        "feature_importance": feature_importance,
    }
