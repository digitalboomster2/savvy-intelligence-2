# Project Context – Savvy Intelligence Layer (Level 3)

**Main reference document:** Partnership Memorandum & Technical Annex (Savvy Bee × Noun MFB) – see project ref doc / SAVVYNOUNMFB.

This project implements **Layer 3 – Savvy Intelligence Middleware** only.

## Layer breakdown

| Layer | Scope |
|-------|--------|
| **Layer 1** | Regulated Core (Banking) – accounts, wallets, transactions, compliance, execution |
| **Layer 2** | Secure API Layer – tokenized identifiers, event-driven signals, data ingestion contracts |
| **Layer 3** | **Savvy Intelligence Middleware (this project)** – Financial Readiness, Stress & Volatility, Fraud Detection, Explainable Advisory |

We are **not** building banking infrastructure, handling real funds, building credit scoring, calculating interest, or executing transactions. We build **advisory-only intelligence**.

## Intelligence Core (deterministic Phase 1)

- **Input:** Structured user financial data (synthetic for now): `monthly_income`, `monthly_expenses`, `savings_balance`, `transactions_last_30_days`.
- **Output:** `{ readiness, stress, fraud, explanation }` – all deterministic, explainable, modular.

## Principles

1. **Core engines are pure logic** – no FastAPI/DB in core; input dict → output dict.
2. **Deterministic first** – no deep learning; we build feature space and baselines first.
3. **Explainability mandatory** – every flag includes evidence; every tier is traceable to metrics.

## Implemented modules

- `app/core/readiness.py` – Financial Readiness Engine (tiers: Stable / Transitional / Vulnerable)
- `app/core/stress.py` – Stress & Volatility Detection (spending spike, deficits, savings drop)
- `app/core/fraud.py` – Basic anomaly detection (amount outlier, velocity spike)
- `app/core/explain.py` – Explainability layer (narrative + traceability)
- `app/core/run_intelligence.py` – Single entrypoint: `run_intelligence(user_data)` → full output

Later phases may introduce ML augmentation; the current deterministic logic defines features, baselines, and auditable outputs.
