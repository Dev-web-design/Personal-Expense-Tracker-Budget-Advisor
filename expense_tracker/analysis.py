"""analysis.py - Pandas cleaning, NumPy statistics, Matplotlib charts (Unit 4)."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from storage import CSV_PATH, load_budgets
from models import flatten_budgets

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
BLUE, ORANGE, AQUA, GREY = "#257de0", "#f47230", "#00b894", "#8a8a8a"
PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600",
           "#ee7fac", "#008a17", "#6a4ce2", "#8a8a8a"]


def load_and_clean(path=CSV_PATH):
    """Load CSV into Pandas and clean it. Returns (clean_df, report_dict)."""
    df = pd.read_csv(path)
    report = {"rows_loaded": len(df)}
    report["duplicates_removed"] = int(df.duplicated().sum())
    df = df.drop_duplicates()
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    report["missing_amount_dropped"] = int(df["amount"].isna().sum())
    df = df.dropna(subset=["amount"])
    report["missing_category_filled"] = int(df["category"].isna().sum())
    report["missing_note_filled"] = int(df["note"].isna().sum())
    df["category"] = df["category"].fillna("Uncategorized")
    df["note"] = df["note"].fillna("")
    df["date"] = pd.to_datetime(df["date"])
    df["month"] = df["date"].dt.to_period("M").astype(str)
    report["rows_after_cleaning"] = len(df)
    return df, report


def _style(ax, title, xlabel="", ylabel=""):
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)


def chart_monthly_by_category(exp):
    pivot = exp.pivot_table(index="month", columns="category",
                            values="amount", aggfunc="sum", fill_value=0)
    top = pivot.sum().sort_values(ascending=False)
    keep = list(top.index[:6])
    pivot["Other"] = pivot.drop(columns=keep).sum(axis=1)
    pivot = pivot[keep + ["Other"]]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    bottom = np.zeros(len(pivot))
    for i, col in enumerate(pivot.columns):
        ax.bar(pivot.index, pivot[col], bottom=bottom, label=col,
               color=PALETTE[i], width=0.62, edgecolor="white", linewidth=1.5)
        bottom += pivot[col].values
    _style(ax, "Monthly spending by category", "Month", "Amount (Rs.)")
    ax.legend(ncol=4, fontsize=8, frameon=False, loc="upper center",
              bbox_to_anchor=(0.5, -0.18))
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "chart1_monthly_by_category.png"), dpi=200)
    plt.close(fig)


def chart_income_vs_spend(df):
    m = df.pivot_table(index="month", columns="type", values="amount",
                       aggfunc="sum", fill_value=0)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(m.index, m["Income"], color=BLUE, marker="o", linewidth=2, markersize=8,
            markeredgecolor="white", markeredgewidth=2, label="Income")
    ax.plot(m.index, m["Expense"], color=ORANGE, marker="o", linewidth=2, markersize=8,
            markeredgecolor="white", markeredgewidth=2, label="Expense")
    _style(ax, "Income vs spending per month", "Month", "Amount (Rs.)")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "chart2_income_vs_spending.png"), dpi=200)
    plt.close(fig)


def chart_histogram(exp):
    amounts = exp[exp["category"] != "Rent"]["amount"].to_numpy()   # rent is fixed
    mean, std = np.mean(amounts), np.std(amounts)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(amounts, bins=15, color=BLUE, edgecolor="white", linewidth=1.5)
    ax.axvline(mean, color=ORANGE, linewidth=2)
    ax.text(mean, ax.get_ylim()[1] * 0.92, f"  mean Rs.{mean:,.0f}", color="#333", fontsize=9)
    _style(ax, "Distribution of expense sizes (rent excluded)", "Expense amount (Rs.)", "Number of transactions")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "chart3_expense_histogram.png"), dpi=200)
    plt.close(fig)


def chart_budget_vs_actual(exp, budgets):
    limits = flatten_budgets(budgets)
    months = exp["month"].nunique()
    avg = exp.groupby("category")["amount"].sum() / months
    cats = [c for c in limits if c in avg.index]
    x = np.arange(len(cats))
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(x - 0.2, [limits[c] for c in cats], 0.38, color=GREY, label="Monthly budget",
           edgecolor="white", linewidth=1.5)
    ax.bar(x + 0.2, [avg[c] for c in cats], 0.38, color=BLUE, label="Average actual",
           edgecolor="white", linewidth=1.5)
    ax.set_xticks(x, cats, rotation=30, ha="right")
    _style(ax, "Budget vs average monthly spend", "", "Amount (Rs.)")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "chart4_budget_vs_actual.png"), dpi=200)
    plt.close(fig)


def write_insights(df, exp, report, path):
    var = exp[exp["category"] != "Rent"]                     # rent is a fixed bill
    amounts = var["amount"].to_numpy()
    mean, std = np.mean(amounts), np.std(amounts)
    outliers = var[var["amount"] > mean + 2 * std]
    by_cat = exp.groupby("category")["amount"].sum().sort_values(ascending=False)
    monthly = df.pivot_table(index="month", columns="type", values="amount",
                             aggfunc="sum", fill_value=0)
    monthly["Saved"] = monthly["Income"] - monthly["Expense"]
    lines = [
        "EXPENSE TRACKER - INSIGHTS SUMMARY",
        "=" * 40,
        f"Cleaning: {report['rows_loaded']} rows loaded, "
        f"{report['duplicates_removed']} duplicates removed, "
        f"{report['missing_amount_dropped']} rows with missing amount dropped, "
        f"{report['missing_category_filled']} missing categories set to 'Uncategorized'.",
        f"Clean records used: {report['rows_after_cleaning']}",
        "",
        f"Total spent: Rs.{exp['amount'].sum():,.2f} | Total income: "
        f"Rs.{df[df['type'] == 'Income']['amount'].sum():,.2f}",
        f"Everyday expenses (rent excluded) - average: Rs.{mean:,.2f} | Median: Rs.{np.median(amounts):,.2f} "
        f"| Std dev: Rs.{std:,.2f}",
        f"Biggest category: {by_cat.index[0]} (Rs.{by_cat.iloc[0]:,.2f}, "
        f"{by_cat.iloc[0] / by_cat.sum():.0%} of spending)",
        f"Smallest category: {by_cat.index[-1]} (Rs.{by_cat.iloc[-1]:,.2f})",
        f"Best saving month: {monthly['Saved'].idxmax()} (Rs.{monthly['Saved'].max():,.2f})",
        f"Worst saving month: {monthly['Saved'].idxmin()} (Rs.{monthly['Saved'].min():,.2f})",
        f"Outlier expenses (> mean + 2 std = Rs.{mean + 2 * std:,.0f}): {len(outliers)}",
    ]
    for _, r in outliers.sort_values("amount", ascending=False).iterrows():
        lines.append(f"   - {r['date'].date()} {r['category']}: Rs.{r['amount']:,.2f}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return lines


def run_full_analysis():
    os.makedirs(OUT_DIR, exist_ok=True)
    df, report = load_and_clean()
    exp = df[df["type"] == "Expense"]                 # filter
    chart_monthly_by_category(exp)
    chart_income_vs_spend(df)
    chart_histogram(exp)
    chart_budget_vs_actual(exp, load_budgets())
    return write_insights(df, exp, report, os.path.join(OUT_DIR, "insights.txt"))


if __name__ == "__main__":
    print("\n".join(run_full_analysis()))
