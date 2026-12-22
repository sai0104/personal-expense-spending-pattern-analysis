"""Rebuild a reproducible demonstration CSV with intentional cleaning cases."""
import random
from datetime import date, timedelta
import csv
from calendar import monthrange
from pathlib import Path

# Monthly target in INR, typical transaction count, seasonal peaks
PLAN = {
    "Rent": (9750, 1, []),
    "Food & Dining": (7441, 27, []),
    "Groceries": (5008, 10, []),
    "Transport": (2400, 18, []),
    "Utilities": (2100, 4, [4, 5, 6]),
    "Shopping": (6244, 5, [10, 11]),
    "Entertainment": (1800, 6, []),
    "Health": (950, 2, []),
    "Education": (997, 2, []),
    "Travel": (1878, 2, [5, 12]),
    "Others": (1211, 3, []),
}
SPECIAL = {
    "Shopping": ("2025-08-09", "Laptop purchase", 52000),
    "Travel": ("2024-12-21", "Holiday trip", 24500),
    "Health": ("2026-02-12", "Dental treatment", 18500),
    "Education": ("2024-04-17", "Certification exam", 14500),
    "Others": ("2026-10-15", "Phone repair", 7800),
}


def generate(seed=42):
    rng = random.Random(seed)
    rows = []
    for category, (target, count, peaks) in PLAN.items():
        total = target * 36 + (12 if category == "Travel" else 0)
        if category in SPECIAL:
            day, note, cost = SPECIAL[category]
            rows.append([day, category, note, cost, "Credit Card"])
            total -= cost
        entries = []
        for i in range(36):
            year, month = divmod(10 + i, 12)
            start = date(2023 + year, month + 1, 1)
            days = [start + timedelta(days=j)
                    for j in range(monthrange(start.year, start.month)[1])]
            weights = [[1, 1, 1, 1, .85, 1.8, 1.5][d.weekday()] for d in days]
            n = count + int(category == "Food & Dining" and i < 21)
            dates = rng.choices(days, weights, k=n)
            if category == "Rent":
                dates = [start]
            if category == "Food & Dining" and i == 35:
                dates[-1] = days[-1]
            for j, day in enumerate(dates):
                factor = rng.uniform(.55, 1.45)
                if category == 'Food & Dining' and (j == 0 or (j == 1 and i < 5)):
                    factor = 4.5
                if start.month in peaks:
                    factor *= 1.25 if category == "Utilities" else 1.75
                if category == "Rent":
                    factor = 1
                mode = rng.choices(["UPI", "Credit Card", "Net Banking", "Cash", "Debit Card"],
                                   [56, 13, 14, 8, 9])[0]
                entries.append([day.isoformat(), category, f"{category} payment {j+1}", factor, mode])
        # Round cumulative allocations to preserve the exact category total.
        scale = total / sum(row[3] for row in entries)
        cumulative = 0
        for row in entries:
            previous = round(cumulative)
            cumulative += row[3] * scale
            row[3] = round(cumulative) - previous
        rows.extend(entries)
    rows.sort()
    invalid = []
    for i in range(20):
        row = rows[i].copy()
        column, value = [(0, ""), (1, ""), (3, ""), (3, 0), (3, -1)][i % 5]
        row[column] = value
        invalid.append(row)
    return rows + rows[:20] + invalid


if __name__ == "__main__":
    with Path("expense_data.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(["date", "category", "description", "amount", "payment_mode"])
        writer.writerows(generate())


