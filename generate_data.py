"""generate_data.py - makes ~150 realistic sample transactions (Jun-Nov 2026).
A few rows are deliberately 'dirty' (duplicates, blank notes/categories, a
blank amount) so the Pandas cleaning step in analysis.py has real work to do."""
import csv
import random
from datetime import date, timedelta

from storage import CSV_PATH, FIELDS

random.seed(42)
CATS = {  # category: (min, max, weight, notes)
    "Food": (150, 900, 22, ["Groceries", "Vegetables", "Milk & bread"]),
    "Eating Out": (120, 700, 14, ["Cafe", "Lunch with friends", "Pizza"]),
    "Transport": (30, 400, 18, ["Metro", "Auto", "Cab"]),
    "Bills": (199, 1200, 6, ["Mobile recharge", "Wi-Fi", "Electricity"]),
    "Entertainment": (100, 800, 8, ["Movie", "OTT plan", "Gaming"]),
    "Shopping": (300, 2500, 7, ["Clothes", "Accessories", "Stationery"]),
    "Health": (100, 1200, 3, ["Pharmacy", "Clinic"]),
    "Education": (200, 1500, 4, ["Course", "Books"]),
}
rows, txn_id = [], 0
start = date(2026, 6, 1)

for month_offset in range(6):
    y, m = 2026, 6 + month_offset
    first = date(y, m, 1)
    # monthly rent + freelance/pocket-money income
    rows.append((first, "Expense", "Rent", 9000, "Hostel/PG rent"))
    rows.append((first + timedelta(days=1), "Income", "Allowance", 12000, "Monthly allowance"))
    for _ in range(random.randint(2, 4)):
        rows.append((first + timedelta(days=random.randint(3, 26)), "Income", "Freelance",
                     random.choice([2500, 3000, 4500, 6000, 8000]), "Client payment"))
    names = list(CATS)
    weights = [CATS[c][2] for c in names]
    for _ in range(random.randint(17, 22)):
        cat = random.choices(names, weights)[0]
        lo, hi, _, notes = CATS[cat]
        amt = round(random.uniform(lo, hi), 2)
        if random.random() < 0.03:          # occasional large outlier
            amt = round(amt * random.uniform(3, 4), 2)
        rows.append((first + timedelta(days=random.randint(0, 27)), "Expense", cat,
                     amt, random.choice(notes)))

rows.sort(key=lambda r: r[0])
records = []
for d, kind, cat, amt, note in rows:
    txn_id += 1
    records.append({"txn_id": txn_id, "date": d.isoformat(), "type": kind,
                    "category": cat, "amount": amt, "note": note})

# ---- inject a few dirty rows -------------------------------------------------
records[10]["note"] = ""
records[25]["note"] = ""
records[40]["category"] = ""                      # missing category
records[55]["amount"] = ""                        # missing amount
records.insert(30, dict(records[29]))             # exact duplicate row
records.insert(80, dict(records[79]))             # exact duplicate row

with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    w.writeheader()
    w.writerows(records)
print(f"Wrote {len(records)} records to {CSV_PATH}")
