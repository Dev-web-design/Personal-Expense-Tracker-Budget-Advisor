"""storage.py - CSV / JSON persistence (Unit 3)."""
import csv
import json
import os

from models import InvalidAmountError, make_transaction, DEFAULT_BUDGETS

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
CSV_PATH = os.path.join(DATA_DIR, "transactions.csv")
BUDGET_PATH = os.path.join(DATA_DIR, "budgets.json")
FIELDS = ["txn_id", "date", "type", "category", "amount", "note"]


def save_transactions(transactions, path=CSV_PATH):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for t in transactions:
            writer.writerow(t.to_row())


def load_transactions(path=CSV_PATH):
    """Return (transactions, skipped_rows). Bad rows raise InvalidAmountError
    inside the model and are collected instead of crashing the program."""
    transactions, skipped = [], []
    if not os.path.exists(path):
        return transactions, skipped
    seen_ids = set()                                   # set: duplicate detection
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                t = make_transaction(row["type"], row["date"], row["category"],
                                     row["amount"], row["note"], row["txn_id"])
            except (InvalidAmountError, ValueError) as err:
                skipped.append((row.get("txn_id"), str(err)))
                continue
            if t.txn_id in seen_ids:
                skipped.append((t.txn_id, "duplicate id"))
                continue
            seen_ids.add(t.txn_id)
            transactions.append(t)
    return transactions, skipped


def load_budgets(path=BUDGET_PATH):
    if not os.path.exists(path):
        save_budgets(DEFAULT_BUDGETS, path)
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_budgets(budgets, path=BUDGET_PATH):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(budgets, f, indent=2)
