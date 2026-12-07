"""models.py - classes, custom exception and budget logic (Unit 2 & 3)."""
from datetime import date, datetime

# ---- Unit 2: nested dict (budget groups -> categories) --------------------
DEFAULT_BUDGETS = {
    "Needs": {"Food": 6000, "Rent": 9000, "Transport": 2000, "Bills": 2500},
    "Wants": {"Entertainment": 2000, "Shopping": 3000, "Eating Out": 2500},
    "Other": {"Health": 1500, "Education": 2000},
}


class InvalidAmountError(Exception):
    """Custom exception: raised when an amount is not a positive number."""

    def __init__(self, value):
        super().__init__(f"Invalid amount '{value}': must be a positive number")
        self.value = value


class Transaction:
    """Base class. Amount is encapsulated (private attribute + property)."""

    _id_counter = 0

    def __init__(self, txn_date, category, amount, note="", txn_id=None):
        if txn_id is None:
            Transaction._id_counter += 1
            txn_id = Transaction._id_counter
        else:
            Transaction._id_counter = max(Transaction._id_counter, int(txn_id))
        self.txn_id = int(txn_id)
        self.date = (txn_date if isinstance(txn_date, date)
                     else datetime.strptime(str(txn_date), "%Y-%m-%d").date())
        self.category = category or "Uncategorized"
        self.note = note or ""
        self._amount = 0.0
        self.amount = amount            # goes through the setter (validation)

    @property
    def amount(self):
        return self._amount

    @amount.setter
    def amount(self, value):
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise InvalidAmountError(value)
        if value <= 0:
            raise InvalidAmountError(value)
        self._amount = value

    kind = "Transaction"

    def signed_amount(self):
        return self._amount

    def to_row(self):
        return {"txn_id": self.txn_id, "date": self.date.isoformat(),
                "type": self.kind, "category": self.category,
                "amount": self._amount, "note": self.note}

    def describe(self):
        return f"{self.date} | {self.kind:<7} | {self.category:<13} | {self.amount:>9,.2f}"


class Expense(Transaction):
    kind = "Expense"

    def signed_amount(self):            # polymorphism: overrides parent
        return -self.amount

    def describe(self):
        return super().describe() + "  (-)"


class Income(Transaction):
    kind = "Income"

    def signed_amount(self):            # polymorphism: overrides parent
        return +self.amount

    def describe(self):
        return super().describe() + "  (+)"


def iter_expenses(transactions):
    """Generator (optional Unit 3 topic): yields expenses one at a time."""
    for t in transactions:
        if t.kind == "Expense":
            yield t


def make_transaction(kind, txn_date, category, amount, note="", txn_id=None):
    """Factory: builds the right subclass from the 'type' text."""
    cls = Income if str(kind).strip().lower() == "income" else Expense
    return cls(txn_date, category, amount, note, txn_id)


# ---- Unit 2: recursion on the nested budget dict ---------------------------
def total_budget(node):
    """Recursively add up every number inside a nested dict."""
    if isinstance(node, dict):
        return sum(total_budget(v) for v in node.values())
    return node


def flatten_budgets(node):
    """Recursively flatten {group: {category: limit}} -> {category: limit}."""
    flat = {}
    for key, val in node.items():
        if isinstance(val, dict):
            flat.update(flatten_budgets(val))
        else:
            flat[key] = val
    return flat


class BudgetManager:
    """Holds category limits and raises alerts when spending crosses them."""

    def __init__(self, budgets=None):
        self._limits = flatten_budgets(budgets or DEFAULT_BUDGETS)

    @property
    def limits(self):
        return dict(self._limits)

    def spent_this_month(self, transactions, year, month):
        spent = {}                                     # dict
        for t in transactions:
            if t.kind == "Expense" and (t.date.year, t.date.month) == (year, month):
                spent[t.category] = spent.get(t.category, 0) + t.amount
        return spent

    def alerts(self, transactions, year, month):
        spent = self.spent_this_month(transactions, year, month)
        out = []
        for cat, used in spent.items():
            limit = self._limits.get(cat)
            if limit and used >= 0.8 * limit:
                level = "EXCEEDED" if used > limit else "WARNING (80%+)"
                out.append((cat, used, limit, level))   # tuple
        return sorted(out, key=lambda a: a[1] / a[2], reverse=True)  # lambda key
