# Model augmentation roadmap

The current **Intelligence Core is deterministic**: rules, thresholds, and the feature space we defined (savings_ratio, income_stability, cashflow_delta, spending spikes, transaction outliers, etc.). That stays the foundation: explainable and auditable.

**Augmentation** = adding ML/deep learning *on top of* the same features (and optionally raw inputs) to improve predictions, while still exposing **why** (e.g. via feature importance, attention, or hybrid rules + model).

---

## Why a separate lab?

- **Main app** (`/`, `/demo`) stays stable, fast, and dependency-light for demos and partners.
- **Lab** = parallel space to try 3D visualisations, deep learning, heavier libs (Plotly, TensorFlow/PyTorch, etc.) without breaking the core.
- You can later promote lab ideas into the main codebase once they’re validated and explainable.

---

## 1. Feature space we already have (inputs to any model)

From the current engines:

| Source   | Features / signals |
|----------|--------------------|
| Readiness | savings_ratio, income_stability, expense_volatility, cashflow_delta |
| Stress   | spending_spike_ratio, consecutive_deficit_months, savings_drop_ratio |
| Fraud    | avg_transaction, max_transaction, transaction_count, amount_anomaly_count, velocity_spike |

These can be the **input vector** for any classifier or regressor. Optionally add raw series (e.g. 6‑month income/expense as a short sequence) for sequence models.

---

## 2. 3D (and 2D) visualisations

**Goal:** See users or segments in **feature space** (e.g. readiness vs stress vs anomaly score) to spot clusters, outliers, and decision boundaries.

- **Tech:** Plotly.js (or Plotly Python + export), or Three.js for full 3D in the browser. Serve static JSON from an endpoint that returns `{ points: [ {x, y, z, label, user_id?} ], axes: [...] }`.
- **Data:** Run the deterministic pipeline on N synthetic (or real) users; collect metrics; optionally reduce dimensions (PCA, t-SNE, UMAP) for 2D/3D.
- **Lab page:** A “Feature space” section with a 3D scatter plot (and 2D toggle). Same data, same features — just visual.

---

## 3. Deep learning (where it fits)

Keep **explainability** in mind: prefer models you can interpret (e.g. feature importance, SHAP) or hybrid (rules + small net).

| Use case | Idea | Explainability |
|----------|------|----------------|
| **Readiness tier** | Small MLP or 1D CNN on the 4 readiness metrics (or on 6‑month series) → Stable / Transitional / Vulnerable. | Use the same metrics as inputs; report which features drove the class (e.g. SHAP or weights). |
| **Stress level** | Classifier on stress signals (spike, deficits, savings drop) or on raw expense series. | Expose which triggers fired + model confidence; optionally attention over time. |
| **Anomaly / fraud** | Autoencoder or simple NN on transaction amounts (and counts) → reconstruction error or anomaly score. | Flag “this dimension contributed most” or “these transactions were outliers”; keep the 3× / velocity rules as a baseline. |
| **Sequence behaviour** | LSTM/Transformer on 6‑month income/expense/savings (or transaction sequences) for “trajectory” or early stress. | Attention or saliency over time steps; narrative: “recent months drove the score.” |

Start small: e.g. **readiness** as a 3‑class classifier on the four metrics we already compute. Train on synthetic data (labels from current deterministic tier); then compare rule-based vs ML tier and confidence in the lab UI.

---

## 4. Lab tech stack (suggested)

- **Same repo, separate entrypoint or /lab:** e.g. `run_lab.py` or a `/lab` route that serves a lab front-end.
- **Backend:** Reuse `app.core` and `app.data`; add `app/lab/` (or `lab/` at repo root) for:
  - `features.py` – build the shared feature vector from `run_intelligence` outputs or directly from user_data.
  - `viz.py` – endpoint that returns points for 3D/2D (and optional PCA/UMAP).
  - `models/` – optional small ML models (e.g. sklearn or Keras); train offline, save weights, load in API.
- **Front-end:** Lab page with Plotly or Three.js for 3D; optional “Run ML readiness” button that calls an experimental endpoint and shows rule vs ML result side by side.
- **Dependencies:** Keep `requirements.txt` minimal for the main app; use `requirements-lab.txt` or a separate venv for lab (pandas, plotly, scikit-learn, tensorflow or torch if you add DL).

---

## 5. Next steps (concrete)

1. **Lab UI:** Add `/lab` page (or separate app) with placeholders: “3D feature space”, “ML-augmented readiness”, “Anomaly model”.
2. **Feature export:** One endpoint that returns `{ features, rule_based_result }` for a user (or for N users) so the lab can plot and train.
3. **3D plot:** Generate N users, compute features, return JSON; lab page renders a 3D scatter (e.g. savings_ratio, income_stability, stress_level or deviation_score).
4. **First ML model:** Train a simple classifier (e.g. sklearn LogisticRegression or a tiny Keras model) on synthetic data using current tiers as labels; in the lab, show “Rule says X, Model says Y” with feature importance.
5. **Explainability:** For any model, always surface which features contributed (and keep the rule-based explanation as fallback).

This keeps the main site clean and demo-ready while you experiment with 3D graphs, deep learning, and model augmentation in the lab.
