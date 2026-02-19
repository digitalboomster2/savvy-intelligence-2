import random
import numpy as np


def generate_user(user_id: int):
    # --- Base income ---
    base_income = random.randint(150_000, 400_000)
    income_variation = random.uniform(0.02, 0.15)

    monthly_income = [
        round(np.random.normal(base_income, base_income * income_variation), 2)
        for _ in range(6)
    ]

    # --- Base expenses ---
    expense_ratio = random.uniform(0.5, 0.9)
    base_expense = base_income * expense_ratio
    expense_variation = random.uniform(0.05, 0.25)

    monthly_expenses = [
        round(np.random.normal(base_expense, base_expense * expense_variation), 2)
        for _ in range(6)
    ]

    # --- Savings ---
    savings_balance = []
    running_savings = random.randint(100_000, 500_000)

    for i in range(6):
        delta = monthly_income[i] - monthly_expenses[i]
        running_savings += delta
        savings_balance.append(round(running_savings, 2))

    # --- Transactions (last 30 days) ---
    avg_transaction = random.randint(3_000, 25_000)
    transaction_count = random.randint(20, 60)

    transactions = [
        round(np.random.normal(avg_transaction, avg_transaction * 0.5), 2)
        for _ in range(transaction_count)
    ]

    # --- Inject anomaly for some users ---
    if random.random() < 0.15:
        # Fraud-like anomaly
        transactions.append(round(avg_transaction * random.uniform(3, 6), 2))

    if random.random() < 0.20:
        # Stress spike in last month expenses
        monthly_expenses[-1] *= random.uniform(1.3, 1.6)

    return {
        "user_id": str(user_id),
        "monthly_income": monthly_income,
        "monthly_expenses": monthly_expenses,
        "savings_balance": savings_balance,
        "transactions_last_30_days": transactions,
    }


def generate_dataset(n_users=100):
    return [generate_user(i) for i in range(n_users)]


def save_dataset_to_csv(dataset, filename: str = "synthetic_users.csv"):
    """Save a dataset (list of user dicts) to CSV in the project root.

    The CSV flattens 6-month series into columns:
      income_m1..income_m6, expense_m1..expense_m6, savings_m1..savings_m6

    Also includes `transaction_count` and `average_transaction`.

    Uses Python's built-in `csv` module and writes the file to the
    project root (two parents above this file).
    Returns the written file path as a string.
    """
    import csv
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    out_path = root / filename

    headers = ["user_id"]
    headers += [f"income_m{i}" for i in range(1, 7)]
    headers += [f"expense_m{i}" for i in range(1, 7)]
    headers += [f"savings_m{i}" for i in range(1, 7)]
    headers += ["transaction_count", "average_transaction"]

    # Ensure we can handle empty dataset safely by writing just the header.
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=headers)
        writer.writeheader()

        if not dataset:
            return str(out_path)

        for item in dataset:
            row = {h: "" for h in headers}
            row["user_id"] = item.get("user_id", "")

            incomes = item.get("monthly_income") or []
            expenses = item.get("monthly_expenses") or []
            savings = item.get("savings_balance") or []

            for i in range(6):
                row[f"income_m{i+1}"] = incomes[i] if i < len(incomes) else ""
                row[f"expense_m{i+1}"] = expenses[i] if i < len(expenses) else ""
                row[f"savings_m{i+1}"] = savings[i] if i < len(savings) else ""

            transactions = item.get("transactions_last_30_days") or []
            tcount = len(transactions)
            avg = float(sum(transactions) / tcount) if tcount else 0.0

            row["transaction_count"] = tcount
            row["average_transaction"] = round(avg, 2)

            writer.writerow(row)

    return str(out_path)


if __name__ == "__main__":
    # Generate 3 users, save CSV to project root, and print users
    data = generate_dataset(3)
    try:
        save_dataset_to_csv(data, "synthetic_users.csv")
        print("Saved synthetic_users.csv to project root.")
    except Exception as e:
        print(f"Failed to save CSV: {e}")

    for user in data:
        print(user)
        print("------")
