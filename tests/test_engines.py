from app.core.readiness import evaluate_readiness


def test_readiness_empty():
    r = evaluate_readiness([])
    assert r["ready"] is False and r["score"] == 0.0


def test_readiness_threshold():
    # mean([1,1,1]) == 1.0 which is > default threshold 0.5
    r = evaluate_readiness([1, 1, 1])
    assert r["ready"] is True
