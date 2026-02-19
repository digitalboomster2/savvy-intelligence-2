# Savvy Intelligence

Layer 3 Intelligence Middleware: readiness, stress, fraud detection, and explainable advisory.

## Quickstart

1. **Create venv and install deps** (from project root):
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Run it** (from project root):

   | What you want | Command |
   |---------------|--------|
   | **Start the API server** | `python run.py` or `python run.py serve` |
   | **Try without server** (demo) | `python run.py demo` |

   Then open **http://127.0.0.1:8000** (goes to demo), **http://127.0.0.1:8000/about** for background, **http://127.0.0.1:8000/lab** for the ML lab, or **http://127.0.0.1:8000/docs** for Swagger.

3. **Call the API** (with server running):
   ```bash
   curl -X POST http://127.0.0.1:8000/evaluate -H "Content-Type: application/json" -d '{"user_data": {"monthly_income":[200000]*6,"monthly_expenses":[150000]*6,"savings_balance":[500000,520000,540000,560000,580000,600000],"transactions_last_30_days":[5000,6000,7000,5000,6000]}}'
   ```

## Deploy (e.g. Render)

- Connect this repo at [render.com](https://render.com) → New Web Service → repo `savvy-intelligence-2`.
- Render will use `render.yaml`: install deps, run `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
- After deploy, your app gets a public URL (e.g. `https://savvy-intelligence-xxx.onrender.com`). Point your tinyurl there so friends can open it.
