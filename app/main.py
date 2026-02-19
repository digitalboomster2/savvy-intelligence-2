from pathlib import Path

try:
    from fastapi import FastAPI
    from fastapi.responses import FileResponse, RedirectResponse
except ImportError:
    FastAPI = None
    FileResponse = None
    RedirectResponse = None

from .core.run_intelligence import run_intelligence
from .data.data_generator import generate_user, generate_dataset

_STATIC_DIR = Path(__file__).resolve().parent / "static"


# Create `app` only if FastAPI is available. This allows running
# the module as a script on systems without FastAPI installed.
app = FastAPI(title="Savvy Intelligence") if FastAPI else None


def root():
    """Default: send visitors to the step-by-step demo."""
    return RedirectResponse(url="/demo", status_code=302)


def welcome_page():
    """Background / explanation page for newbies (main app story)."""
    path = _STATIC_DIR / "welcome.html"
    if not path.exists():
        return {"app": "Savvy Intelligence", "demo": "/demo", "docs": "/docs"}
    return FileResponse(path, media_type="text/html")


def api_info():
    """Programmatic API info (for tools / devs)."""
    return {
        "app": "Savvy Intelligence",
        "demo": "http://127.0.0.1:8000/demo",
        "docs": "http://127.0.0.1:8000/docs",
        "health": "http://127.0.0.1:8000/health",
        "evaluate": "POST http://127.0.0.1:8000/evaluate",
    }


def demo_page():
    """Simple demo page for laymen – same origin so no CORS."""
    path = _STATIC_DIR / "demo.html"
    if not path.exists():
        return {"error": "Demo page not found."}
    return FileResponse(path, media_type="text/html")


def health():
    return {"status": "ok"}


def evaluate(payload: dict):
    """Run Intelligence Core on structured user financial data.

    Payload should contain a single user dict, e.g.:
      user_data: { monthly_income, monthly_expenses, savings_balance, transactions_last_30_days }

    Returns: { readiness, stress, fraud, explanation }
    """
    user_data = payload.get("user_data") or payload.get("data") or payload
    result = run_intelligence(user_data)
    return result


def sample_user():
    """Return one synthetic user for the demo page (new random each time)."""
    import random
    return generate_user(random.randint(1, 99999))


def lab_page():
    """Model augmentation lab – experiments, 3D, ML (parallel to main demo)."""
    path = _STATIC_DIR / "lab.html"
    if not path.exists():
        return {"error": "Lab page not found."}
    return FileResponse(path, media_type="text/html")


def lab_features(n: int = 50):
    """Export feature vectors for N synthetic users (for 3D viz / ML training)."""
    if n < 1 or n > 500:
        n = 50
    users = generate_dataset(n)
    out = []
    for u in users:
        result = run_intelligence(u)
        r = result.get("readiness") or {}
        s = result.get("stress") or {}
        f = result.get("fraud") or {}
        metrics = r.get("metrics") or {}
        out.append({
            "user_id": u.get("user_id"),
            "features": {
                "savings_ratio": metrics.get("savings_ratio"),
                "income_stability": metrics.get("income_stability"),
                "expense_volatility": metrics.get("expense_volatility"),
                "cashflow_delta": metrics.get("cashflow_delta"),
            },
            "readiness_tier": r.get("tier"),
            "readiness_confidence": r.get("confidence"),
            "stress_level": s.get("level"),
            "fraud_risk": f.get("risk_level"),
            "fraud_deviation_score": f.get("deviation_score"),
        })
    return {"n": len(out), "points": out}


def lab_predict_readiness(payload: dict):
    """Rule vs ML readiness: returns rule_tier, model_tier, model_confidence, feature_importance."""
    try:
        from app.lab.readiness_model import predict_readiness
    except ImportError:
        return {"error": "Lab model not available (install scikit-learn)."}
    user_data = payload.get("user_data") or payload.get("data") or payload
    return predict_readiness(user_data, run_rule=True)


if app:
    app.get("/")(root)
    app.get("/about")(welcome_page)
    app.get("/api")(api_info)
    app.get("/demo")(demo_page)
    app.get("/lab")(lab_page)
    app.get("/lab/features")(lab_features)
    app.post("/lab/predict-readiness")(lab_predict_readiness)
    app.get("/sample-user")(sample_user)
    app.get("/health")(health)
    app.post("/evaluate")(evaluate)


def _print_sample_users(n: int = 3):
    users = generate_dataset(n)
    for u in users:
        print(u)
        print("------")


if __name__ == "__main__":
    _print_sample_users(3)
