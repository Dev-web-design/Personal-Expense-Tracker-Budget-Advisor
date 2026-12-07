"""main.py - menu-driven console app (Unit 1)."""
from datetime import date, datetime

from analysis import run_full_analysis
from models import (BudgetManager, InvalidAmountError, iter_expenses,
                    make_transaction, total_budget)
from storage import load_budgets, load_transactions, save_transactions


def ask_date():
    while True:
        raw = input("Date (YYYY-MM-DD, Enter = today): ").strip()
        if not raw:
            return date.today()
        try:
            return datetime.strptime(raw, "%Y-%m-%d").date()
        except ValueError:
            print("  Invalid date format, try again.")


def add_transaction(transactions, kind):
    category = input("Category: ").strip().title()
    if not category:
        print("  Category cannot be empty.")
        return
    txn_date = ask_date()
    try:
        amount = float(input("Amount (Rs.): "))            # type casting
        note = input("Note (optional): ").strip()
        txn = make_transaction(kind, txn_date, category, amount, note)
    except ValueError:
        print("  Amount must be a number.")
        return
    except InvalidAmountError as err:
        print(f"  {err}")
        return
    transactions.append(txn)
    save_transactions(transactions)
    print(f"  Saved: {txn.describe()}")


def view_transactions(transactions):
    if not transactions:
        print("  No transactions yet.")
        return
    recent = sorted(transactions, key=lambda t: t.date, reverse=True)[:15]  # lambda
    print(f"\n{'Date':<12}| {'Type':<8}| {'Category':<14}| {'Amount':>9}")
    print("-" * 52)
    for t in recent:
        print(t.describe())


def search_by_category(transactions):
    word = input("Search category/note text: ").strip().lower()
    matches = [t for t in transactions
               if word in t.category.lower() or word in t.note.lower()]  # list comp
    print(f"  {len(matches)} match(es)")
    for t in matches[:20]:
        print("  " + t.describe())


def category_frequency(transactions):
    freq = {}
    for t in transactions:
        if t.kind == "Expense":
            freq[t.category] = freq.get(t.category, 0) + 1          # frequency count
    for cat, n in sorted(freq.items(), key=lambda kv: kv[1], reverse=True):
        print(f"  {cat:<14} {'#' * n} ({n})")


def monthly_report(transactions):
    income = sum(t.amount for t in transactions if t.kind == "Income")
    spent = sum(t.amount for t in iter_expenses(transactions))        # generator
    print(f"  Total income : Rs.{income:>10,.2f}")
    print(f"  Total expense: Rs.{spent:>10,.2f}")
    print(f"  Balance      : Rs.{income - spent:>10,.2f}")


def budget_alerts(transactions, manager):
    for year, month in sorted({(t.date.year, t.date.month) for t in transactions})[-1:]:
        alerts = manager.alerts(transactions, year, month)
        print(f"  Month {year}-{month:02d}:")
        if not alerts:
            print("  All categories are within budget.")
        for cat, used, limit, level in alerts:
            print(f"  [{level}] {cat}: Rs.{used:,.0f} of Rs.{limit:,.0f}")


MENU = """
===== PERSONAL EXPENSE TRACKER =====
1. Add expense        5. Category frequency
2. Add income         6. Budget alerts
3. View recent        7. Summary
4. Search             8. Run analysis & charts
0. Exit
"""


def main():
    transactions, skipped = load_transactions()
    budgets = load_budgets()
    manager = BudgetManager(budgets)
    print(f"Loaded {len(transactions)} transactions "
          f"({len(skipped)} bad/duplicate rows skipped).")
    print(f"Total monthly budget: Rs.{total_budget(budgets):,}")
    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        elif choice == "1":
            add_transaction(transactions, "Expense")
        elif choice == "2":
            add_transaction(transactions, "Income")
        elif choice == "3":
            view_transactions(transactions)
        elif choice == "4":
            search_by_category(transactions)
        elif choice == "5":
            category_frequency(transactions)
        elif choice == "6":
            budget_alerts(transactions, manager)
        elif choice == "7":
            monthly_report(transactions)
        elif choice == "8":
            print("\n".join(run_full_analysis()))
            print("  Charts saved in the output/ folder.")
        else:
            print("  Invalid choice, enter 0-8.")
            continue


if __name__ == "__main__":
    main()
