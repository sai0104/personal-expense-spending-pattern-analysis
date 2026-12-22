import argparse
import os

import pandas as pd
import numpy as np


DATA_FILE = "expense_data.csv"
OUT_DIR = "output"
MONTHLY_INCOME = 45000
BUDGET = {"Rent": 10000, "Food & Dining": 7000, "Groceries": 4500,
        "Transport": 2500, "Utilities": 2200, "Shopping": 5500,
        "Entertainment": 2000, "Health": 1000, "Education": 800,
        "Travel": 2000, "Others": 1000}
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
            "Saturday", "Sunday"]



def load_data(path):
    """Load the CSV file, clean it and add helper columns."""
    raw = pd.read_csv(path)
    raw["date"] = pd.to_datetime(raw["date"], errors="coerce")
    raw["amount"] = pd.to_numeric(raw["amount"], errors="coerce")
    raw["category"] = raw["category"].str.strip().replace("", np.nan)
    raw["payment_mode"] = raw["payment_mode"].fillna("Unknown")
    df = raw.drop_duplicates()
    df = df.dropna(subset=["date", "category", "amount"])
    df = df[(df["amount"] > 0) & np.isfinite(df["amount"])].sort_values("date").reset_index(drop=True)
    if df.empty:
        raise ValueError("No valid expenses found")
    df["month"] = df["date"].dt.to_period("M").astype(str)
    df["weekday"] = df["date"].dt.day_name()
    print("Records read:", len(raw), "| Removed:", len(raw) - len(df),
            "| Clean records:", len(df))
    return df


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, name), dpi=150)
    import matplotlib.pyplot as plt
    plt.close(fig)


def category_analysis(df, charts=True):
    """Total spending and share of every category."""
    g = df.groupby("category")["amount"]
    t = pd.DataFrame({"total_Rs": g.sum(), "share_%": (g.sum() / df["amount"].sum() * 100).round(1),
                              "transactions": g.count(), "avg_per_txn": g.mean().round(0)})
    t = t.sort_values("total_Rs", ascending=False)
    if charts:
        import matplotlib.pyplot as plt
        import seaborn as sns
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5))
        a1.barh(t.index[::-1], t["total_Rs"][::-1] / 1000, color="#2a9d8f")
        a1.set_title("Total Spending by Category")
        a1.set_xlabel("Amount (Rs. thousand)")
        top = t.head(6)
        vals = list(top["total_Rs"]) + [t["total_Rs"].iloc[6:].sum()]
        names = list(top.index) + ["Other categories"]
        a2.pie(vals, labels=names, autopct="%1.1f%%", startangle=90,
                    wedgeprops={"width": 0.45}, colors=sns.color_palette("Set2"))
        a2.set_title("Share of Total Spending")
        save(fig, "category_spending.png")
    return t


def monthly_trend(df, charts=True):
    """Monthly spending with a 3-month moving average and savings."""
    m = df.groupby("month")["amount"].sum().to_frame("spent")
    m["MA3"] = m["spent"].rolling(3).mean().round(0)
    m["saved"] = MONTHLY_INCOME - m["spent"]
    m["saving_%"] = (m["saved"] / MONTHLY_INCOME * 100).round(1)
    if charts:
        import matplotlib.pyplot as plt
        import seaborn as sns
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(m.index, m["spent"], marker="o", label="Monthly spending", color="#1f77b4")
        ax.plot(m.index, m["MA3"], label="3-month average", color="#ff7f0e", linewidth=2.5)
        ax.axhline(MONTHLY_INCOME, color="#d62728", linestyle="--", label="Monthly income")
        ax.set_xticks(range(0, len(m), 3))
        ax.set_xticklabels(m.index[::3], rotation=45)
        ax.set_title("Monthly Spending Trend")
        ax.set_ylabel("Amount (Rs.)")
        ax.legend()
        save(fig, "monthly_trend.png")
    return m.tail()


def habit_analysis(df, charts=True):
    """Average spending per weekday and share of every payment mode."""
    days = df.groupby("weekday")["amount"].sum()
    n_days = pd.Series(pd.date_range(df["date"].min(), df["date"].max()).day_name()).value_counts()
    per_day = (days / n_days).reindex(DAY_ORDER).round(0)
    mode = df.groupby("payment_mode")["amount"].sum().sort_values(ascending=False)
    mode_pct = (mode / mode.sum() * 100).round(1)
    if charts:
        import matplotlib.pyplot as plt
        import seaborn as sns
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5))
        a1.bar([d[:3] for d in DAY_ORDER], per_day.values,
                  color=["#4c78a8"] * 5 + ["#e45756"] * 2)
        a1.set_title("Average Spending per Day of the Week")
        a1.set_ylabel("Amount (Rs.)")
        a2.bar(mode_pct.index, mode_pct.values, color="#f4a261")
        a2.set_title("Spending by Payment Mode")
        a2.set_ylabel("Share of spending (%)")
        save(fig, "spending_habits.png")
    return per_day, mode_pct


def budget_analysis(df, charts=True):
    """Average monthly spending of every category against its budget."""
    months = df["month"].nunique()
    actual = (df.groupby("category")["amount"].sum() / months).round(0)
    t = pd.DataFrame({"budget": pd.Series(BUDGET), "actual": actual})
    t["actual"] = t["actual"].fillna(0)
    t["difference"] = t["actual"] - t["budget"]
    t["status"] = np.where(t["difference"] > 0, "Over", "Within")
    t.loc[t["budget"].isna(), "status"] = "Unbudgeted"
    t = t.sort_values("difference", ascending=False)
    if charts:
        import matplotlib.pyplot as plt
        import seaborn as sns
        fig, ax = plt.subplots(figsize=(11, 5))
        x = np.arange(len(t))
        ax.bar(x - 0.2, t["budget"], 0.4, label="Budget", color="#a8dadc")
        ax.bar(x + 0.2, t["actual"], 0.4, label="Actual (monthly average)",
                    color=["#e63946" if s == "Over" else "#2a9d8f" for s in t["status"]])
        ax.set_xticks(x)
        ax.set_xticklabels(t.index, rotation=35, ha="right")
        ax.set_title("Budget versus Actual Monthly Spending")
        ax.set_ylabel("Amount (Rs.)")
        ax.legend()
        save(fig, "budget_vs_actual.png")
    return t


def anomaly_analysis(df, limit=3, charts=True):
    """Find unusually large expenses using the z-score inside each category."""
    g = df.groupby("category")["amount"]
    d = df.copy()
    d["z_score"] = ((d["amount"] - g.transform("mean")) / g.transform("std")).round(1)
    flag = d[d["z_score"] > limit]
    if charts:
        import matplotlib.pyplot as plt
        import seaborn as sns
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.scatter(d["date"], d["amount"], s=8, color="#9bb7d4", label="Normal expense")
        ax.scatter(flag["date"], flag["amount"], s=60, color="#e63946", label="Unusual expense")
        ax.set_yscale("log")
        ax.set_title("Unusual Expenses (z-score above 3 within category)")
        ax.set_ylabel("Amount (Rs., log scale)")
        ax.legend()
        save(fig, "unusual_expenses.png")
    top = flag.sort_values("amount", ascending=False).head(6)
    return top[["date", "category", "description", "amount", "z_score"]]


def seasonal_heatmap(df, charts=True):
    """Average monthly spending of every category in each calendar month."""
    m = df.pivot_table(index="month", columns="category", values="amount",
                            aggfunc="sum", fill_value=0)
    m["mon"] = m.index.str[5:]
    s = (m.groupby("mon").mean().T / 1000).round(1)
    s.columns = pd.to_datetime(s.columns, format="%m").strftime("%b")
    if charts:
        import matplotlib.pyplot as plt
        import seaborn as sns
        fig, ax = plt.subplots(figsize=(11, 6))
        sns.heatmap(s, annot=True, fmt=".1f", cmap="YlOrRd", ax=ax)
        ax.set_title("Average Monthly Spending by Category (Rs. thousand)")
        ax.set_ylabel("")
        save(fig, "seasonal_heatmap.png")
    return s


def dashboard(df, show=True):
    """Interactive dashboard: choose a category with the radio buttons."""
    import matplotlib.pyplot as plt
    import seaborn as sns
    from matplotlib.widgets import RadioButtons
    fig = plt.figure(figsize=(14, 8))
    fig.suptitle("Personal Expense Analysis - Dashboard", fontsize=16,
                      fontweight="bold")
    axes = [fig.add_axes(r) for r in ([0.29, 0.57, 0.30, 0.3], [0.69, 0.57, 0.28, 0.3],
                                                  [0.29, 0.08, 0.30, 0.3], [0.69, 0.08, 0.28, 0.3])]
    radio_ax = fig.add_axes([0.02, 0.2, 0.15, 0.6])
    options = ["All"] + sorted(df["category"].unique())
    radio = RadioButtons(radio_ax, options)

    def update(sel):
        d = df if sel == "All" else df[df["category"] == sel]
        for a in axes:
              a.clear()
        m = d.groupby("month")["amount"].sum()
        axes[0].plot(m.index, m.values, color="#1f77b4", linewidth=1.2)
        axes[0].plot(m.index, m.rolling(3).mean(), color="#ff7f0e", linewidth=2)
        axes[0].set_xticks(range(0, len(m), 6))
        axes[0].set_xticklabels(m.index[::6], rotation=30)
        axes[0].set_title(f"{sel}: Monthly Spending and 3-month Average")
        w = d.groupby("weekday")["amount"].sum().reindex(DAY_ORDER).fillna(0)
        axes[1].bar([x[:3] for x in DAY_ORDER], w.values / 1000, color="#4c78a8")
        axes[1].set_title("Total Spending by Weekday (Rs. thousand)")
        p = d.groupby("payment_mode")["amount"].sum().sort_values()
        axes[2].barh(p.index, p.values / 1000, color="#f4a261")
        axes[2].set_title("Spending by Payment Mode (Rs. thousand)")
        sns.histplot(d["amount"], bins=30, log_scale=True, color="#2a9d8f", ax=axes[3])
        axes[3].set_title("Distribution of Transaction Amounts")
        axes[3].set_xlabel("Amount (Rs., log scale)")
        fig.canvas.draw_idle()

    radio.on_clicked(update)
    update(options[0])
    fig.savefig(os.path.join(OUT_DIR, "dashboard.png"), dpi=150)
    if show:
        plt.show()
    else:
        plt.close(fig)



def main():
    parser = argparse.ArgumentParser(description="Analyze expense transactions in INR")
    parser.add_argument("--csv", default=DATA_FILE)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--tables-only", action="store_true")
    modes.add_argument("--headless", action="store_true")
    args = parser.parse_args()
    charts = not args.tables_only
    df = load_data(args.csv)
    if charts:
        import matplotlib
        if args.headless:
            matplotlib.use("Agg")
        import seaborn as sns
        sns.set_theme(style="whitegrid")
        os.makedirs(OUT_DIR, exist_ok=True)

    print("Dataset shape:", df.shape)
    print(df.head())
    print("Total (Rs.):", df.amount.sum())
    for title, analyze in [
        ("Category spending", category_analysis),
        ("Monthly trend and savings (last five)", monthly_trend),
        ("Daily averages and payment shares", habit_analysis),
        ("Monthly budget", budget_analysis),
        ("Largest unusual expenses", anomaly_analysis),
        ("Seasonality (Rs. thousand)", seasonal_heatmap),
    ]:
        print("\n" + title)
        result = analyze(df, charts=charts)
        for table in result if isinstance(result, tuple) else [result]:
            print(table.to_string())
    if charts:
        dashboard(df, show=not args.headless)


if __name__ == "__main__":
    main()

