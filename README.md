# Personal Expense Tracker & Budget Advisor

CSE101 – Programming for Problem Solving Using Python | Capstone Mini-Project #4
B.Sc. (Hons.) Data Science, K.R. Mangalam University

A menu-driven console app that records income and expenses, stores them in CSV/JSON,
warns when a category budget is close to or over its limit, and turns the data into
charts and a written insights summary.

## Features
- Add expenses and income with input validation (bad dates, text or negative amounts are rejected)
- Category budgets (JSON) with alerts at 80% and 100% of the limit
- View recent transactions, search by category or note, category frequency, income/expense summary
- Pandas cleaning (duplicates, missing values), NumPy statistics, four Matplotlib charts
- Insights written to `output/insights.txt`

## Project structure
| File / folder | Purpose |
|---|---|
| `models.py` | `Transaction`, `Expense`, `Income`, `BudgetManager`, `InvalidAmountError`, recursion, generator |
| `storage.py` | Save/load transactions (CSV) and budgets (JSON) |
| `analysis.py` | Pandas cleaning, NumPy stats, charts, insights file |
| `main.py` | Menu-driven application (run this) |
| `generate_data.py` | Creates 149 sample transactions (Jun–Nov 2026, fixed seed) |
| `data/` | `transactions.csv`, `budgets.json` |
| `output/` | `chart1`–`chart4` PNG files and `insights.txt` |
| `docs/` | Flowcharts, class diagram (Graphviz source + PNG), screenshots |
| `report/` | Project report (Word and PDF) |

## Requirements
Python 3.9+ and the packages in `requirements.txt` (pandas, numpy, matplotlib).

```
pip install -r requirements.txt
```

## How to run
```
python generate_data.py   # optional: rebuilds the sample data (overwrites data/transactions.csv)
python main.py            # start the app
python analysis.py        # or build charts + insights directly
```

Run all commands from inside this folder.

## Menu
```
1. Add expense        5. Category frequency
2. Add income         6. Budget alerts
3. View recent        7. Summary
4. Search             8. Run analysis & charts
0. Exit
```

## Notes
- The sample data are synthetic. A few rows are deliberately dirty (2 duplicates, 1 blank amount,
  1 blank category) so the cleaning step has something to do: 149 rows load, 146 remain after cleaning.
- `generate_data.py` overwrites `data/transactions.csv`, including anything added through the menu.
- Budgets live in `data/budgets.json` (nested groups: Needs / Wants / Other).

