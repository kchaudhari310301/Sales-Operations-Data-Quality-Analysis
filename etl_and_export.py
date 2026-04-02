"""
etl_and_export.py
------------------
Loads raw sales data, runs all validation checks,
cleans the dataset, calculates KPIs, and exports
results to an Excel dashboard with multiple sheets.

Run after: generate_data.py
Output:    outputs/sales_kpi_dashboard.xlsx
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# ── LOAD DATA ──────────────────────────────────────────────
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["order_date", "ship_date"])
    print(f"[ETL] Loaded {len(df):,} raw records")
    return df


# ── VALIDATION CHECKS ──────────────────────────────────────
def run_validation(df: pd.DataFrame) -> pd.DataFrame:
    checks = {
        "null_sales":        df["sales"].isnull().sum(),
        "null_profit":       df["profit"].isnull().sum(),
        "null_customer_id":  df["customer_id"].isnull().sum(),
        "null_region":       df["region"].isnull().sum(),
        "negative_sales":    (df["sales"] <= 0).sum(),
        "duplicate_orders":  df.duplicated(subset="order_id").sum(),
        "date_errors":       (df["ship_date"] < df["order_date"]).sum(),
        "invalid_discounts": (~df["discount"].between(0, 1)).sum(),
    }
    report = pd.DataFrame(list(checks.items()), columns=["Check", "Issues Found"])
    report["Status"] = report["Issues Found"].apply(lambda x: "✅ PASS" if x == 0 else "⚠️ FLAG")
    print(f"\n[VALIDATION] Issues found:")
    print(report.to_string(index=False))
    return report


# ── CLEAN DATA ─────────────────────────────────────────────
def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df[
        df["sales"].notna() &
        df["profit"].notna() &
        df["customer_id"].notna() &
        df["region"].notna() &
        (df["sales"] > 0) &
        (df["ship_date"] >= df["order_date"]) &
        df["discount"].between(0, 1)
    ]
    df = df.drop_duplicates(subset="order_id")
    print(f"\n[CLEAN] {before:,} → {len(df):,} records ({before - len(df)} removed)")
    return df.reset_index(drop=True)


# ── KPI CALCULATIONS ───────────────────────────────────────
def calc_regional_kpis(df):
    return df.groupby("region").agg(
        total_orders=("order_id", "count"),
        total_sales=("sales", "sum"),
        total_profit=("profit", "sum"),
        avg_order_value=("sales", "mean"),
    ).round(2).reset_index().sort_values("total_sales", ascending=False)


def calc_category_kpis(df):
    return df.groupby("category").agg(
        total_orders=("order_id", "count"),
        total_sales=("sales", "sum"),
        total_profit=("profit", "sum"),
        avg_discount=("discount", "mean"),
    ).round(2).reset_index().sort_values("total_sales", ascending=False)


def calc_monthly_trend(df):
    df["month"] = df["order_date"].dt.to_period("M").astype(str)
    return df.groupby("month").agg(
        total_orders=("order_id", "count"),
        monthly_sales=("sales", "sum"),
        monthly_profit=("profit", "sum"),
    ).round(2).reset_index()


def calc_delivery_kpis(df):
    df["delivery_days"] = (df["ship_date"] - df["order_date"]).dt.days
    return df.groupby("ship_mode").agg(
        total_shipments=("order_id", "count"),
        avg_delivery_days=("delivery_days", "mean"),
        min_days=("delivery_days", "min"),
        max_days=("delivery_days", "max"),
    ).round(1).reset_index().sort_values("avg_delivery_days")


def calc_top_products(df):
    return df.groupby(["product_name", "category"]).agg(
        times_ordered=("order_id", "count"),
        total_sales=("sales", "sum"),
        total_profit=("profit", "sum"),
    ).round(2).reset_index().sort_values("total_profit", ascending=False).head(10)


# ── CHARTS ─────────────────────────────────────────────────
def save_charts(df, regional, monthly):
    os.makedirs("outputs", exist_ok=True)

    # Sales by region bar chart
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(regional["region"], regional["total_sales"], color="steelblue", edgecolor="white")
    ax.set_title("Total Sales by Region", fontweight="bold")
    ax.set_ylabel("Total Sales ($)")
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig("outputs/sales_by_region.png", dpi=150)
    plt.close()

    # Monthly sales trend line chart
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.plot(monthly["month"], monthly["monthly_sales"], marker="o", color="steelblue", linewidth=2)
    ax.fill_between(monthly["month"], monthly["monthly_sales"], alpha=0.1, color="steelblue")
    ax.set_title("Monthly Sales Trend", fontweight="bold")
    ax.set_ylabel("Sales ($)")
    ax.set_xlabel("Month")
    plt.xticks(rotation=45, ha="right")
    ax.grid(linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig("outputs/monthly_sales_trend.png", dpi=150)
    plt.close()

    print("[CHARTS] Saved to outputs/")


# ── EXPORT TO EXCEL ────────────────────────────────────────
def export_dashboard(validation, regional, category, monthly, delivery, top_products, df_clean):
    os.makedirs("outputs", exist_ok=True)
    path = "outputs/sales_kpi_dashboard.xlsx"
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        validation.to_excel(writer,     sheet_name="Data Validation",   index=False)
        regional.to_excel(writer,       sheet_name="Regional KPIs",     index=False)
        category.to_excel(writer,       sheet_name="Category KPIs",     index=False)
        monthly.to_excel(writer,        sheet_name="Monthly Trend",     index=False)
        delivery.to_excel(writer,       sheet_name="Delivery Analysis", index=False)
        top_products.to_excel(writer,   sheet_name="Top Products",      index=False)
        df_clean.head(500).to_excel(writer, sheet_name="Clean Data Sample", index=False)
    print(f"\n[EXPORT] Dashboard saved → {path}")


# ── MAIN ───────────────────────────────────────────────────
if __name__ == "__main__":
    df_raw      = load_data("data/superstore_raw.csv")
    validation  = run_validation(df_raw)
    df_clean    = clean_data(df_raw)

    regional    = calc_regional_kpis(df_clean)
    category    = calc_category_kpis(df_clean)
    monthly     = calc_monthly_trend(df_clean)
    delivery    = calc_delivery_kpis(df_clean)
    top_products= calc_top_products(df_clean)

    save_charts(df_clean, regional, monthly)
    export_dashboard(validation, regional, category, monthly, delivery, top_products, df_clean)

    print("\n✅ Pipeline complete. Open outputs/sales_kpi_dashboard.xlsx")
