"""Configuration constants and thresholds."""

READINESS_THRESHOLD = 0.5
STRESS_THRESHOLD = 0.7
FRAUD_SCORE_THRESHOLD = 0.8

# Fraud (deterministic anomaly detection)
FRAUD_AMOUNT_MULTIPLIER = 3.0   # transaction > this * avg → amount anomaly
FRAUD_VELOCITY_MULTIPLIER = 2.0  # count > this * baseline → velocity spike
FRAUD_BASELINE_TRANSACTION_COUNT = 40  # "normal" 30-day count for velocity
