"""
generate_data.py
-----------------
Generates a realistic Superstore-style sales dataset (10,000 records).
Run this first before running any other scripts.
"""

import pandas as pd
import numpy as np
import os
from datetime import timedelta, date

np.random.seed(42)
n = 10000

# Base date range
start_date = date(2021, 1, 1)
order_dates = [start_date + timedelta(days=int(x)) for x in np.random.randint(0, 730, n)]
ship_dates = [d + timedelta(days=int(x)) for d, x in zip(order_dates, np.random.randint(1, 8, n))]

regions     = np.random.choice(["East", "West", "Central", "South"], n, p=[0.3, 0.3, 0.2, 0.2])
categories  = np.random.choice(["Technology", "Furniture", "Office Supplies"], n, p=[0.3, 0.3, 0.4])
ship_modes  = np.random.choice(["First Class", "Second Class", "Standard Class", "Same Day"], n, p=[0.15, 0.2, 0.55, 0.1])
segments    = np.random.choice(["Consumer", "Corporate", "Home Office"], n, p=[0.5, 0.3, 0.2])

products = {
    "Technology":      ["Laptop", "Monitor", "Keyboard", "Mouse", "Printer", "Tablet", "Headphones"],
    "Furniture":       ["Chair", "Desk", "Bookcase", "Table", "Filing Cabinet", "Sofa"],
    "Office Supplies": ["Binders", "Paper", "Pens", "Folders", "Stapler", "Tape", "Scissors"]
}
product_names = [np.random.choice(products[c]) for c in categories]

sales   = np.round(np.random.uniform(20, 5000, n), 2)
discount= np.round(np.random.choice([0, 0.1, 0.2, 0.3, 0.4, 0.5], n, p=[0.5, 0.2, 0.1, 0.1, 0.05, 0.05]), 2)
profit  = np.round(sales * np.random.uniform(0.05, 0.35, n) * (1 - discount), 2)
quantity= np.random.randint(1, 15, n)

df = pd.DataFrame({
    "order_id":     [f"ORD-{i:05d}" for i in range(n)],
    "order_date":   [d.strftime("%Y-%m-%d") for d in order_dates],
    "ship_date":    [d.strftime("%Y-%m-%d") for d in ship_dates],
    "ship_mode":    ship_modes,
    "customer_id":  [f"CUST-{np.random.randint(1, 800):04d}" for _ in range(n)],
    "segment":      segments,
    "region":       regions,
    "category":     categories,
    "product_name": product_names,
    "sales":        sales,
    "quantity":     quantity,
    "discount":     discount,
    "profit":       profit,
})

# Introduce data quality issues for validation exercises
# 1. Inject nulls
for col in ["sales", "profit", "customer_id", "region"]:
    null_idx = np.random.choice(df.index, size=40, replace=False)
    df.loc[null_idx, col] = np.nan

# 2. Inject duplicates
dupes = df.sample(30).copy()
df = pd.concat([df, dupes], ignore_index=True)

# 3. Inject negative sales (pricing anomalies)
anomaly_idx = np.random.choice(df.index, size=15, replace=False)
df.loc[anomaly_idx, "sales"] = -abs(df.loc[anomaly_idx, "sales"])

os.makedirs("data", exist_ok=True)
df.to_csv("data/superstore_raw.csv", index=False)
print(f"Generated {len(df):,} records → data/superstore_raw.csv")
print(f"  Nulls injected, duplicates injected, pricing anomalies injected")
print("Run sql/01_data_validation.sql next in DB Browser for SQLite")
