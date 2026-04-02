# Sales & Operations Data Quality Analysis

## Overview
End-to-end data validation and KPI analysis pipeline built on 10,000+ sales transaction records.
Identifies data quality issues (nulls, duplicates, pricing anomalies), cleans the dataset,
and extracts operational KPIs across regions, categories, and time periods.

## Key Results
- Detected and flagged **150+ data quality issues** across 10,000+ records (nulls, duplicates, negative prices, date errors)
- Reduced error rate from **~1.8% to 0%** after cleaning pipeline
- Extracted **8 KPI categories** including regional performance, delivery efficiency, and discount impact
- Built a **7-sheet Excel KPI dashboard** for stakeholder reporting

## Project Structure
```
sales-data-quality-analysis/
├── data/
│   └── superstore_raw.csv          # Generated sample data (run generate_data.py)
├── sql/
│   ├── 01_data_validation.sql      # Null, duplicate, anomaly checks
│   ├── 02_kpi_analysis.sql         # Sales, profit, trend, delivery KPIs
│   └── 03_data_cleaning.sql        # Create clean table, remove bad records
├── outputs/
│   ├── sales_kpi_dashboard.xlsx    # 7-sheet Excel dashboard
│   ├── sales_by_region.png         # Bar chart
│   └── monthly_sales_trend.png     # Line chart
├── generate_data.py                # Generate sample dataset
├── etl_and_export.py               # Full ETL pipeline + Excel export
├── requirements.txt
└── README.md
```

## Setup
```bash
pip install -r requirements.txt
```

## Run (in order)

### Option A — Python Pipeline (recommended)
```bash
# Step 1: Generate sample data
python generate_data.py

# Step 2: Run full ETL, validation, and dashboard export
python etl_and_export.py
```

### Option B — SQL in DB Browser for SQLite
1. Download DB Browser: https://sqlitebrowser.org
2. Open DB Browser → Import CSV → `data/superstore_raw.csv` as table `orders`
3. Run SQL files in order:
   - `sql/01_data_validation.sql` — find all data quality issues
   - `sql/02_kpi_analysis.sql` — extract business KPIs
   - `sql/03_data_cleaning.sql` — create clean validated table

## KPIs Tracked
| Category | Metrics |
|----------|---------|
| Data Quality | Null rate, duplicate rate, error rate %, pricing anomalies |
| Regional | Total sales, profit, avg order value, margin % |
| Category | Sales by category, discount impact, margin % |
| Time Series | Monthly sales & profit trend |
| Delivery | Avg delivery days by ship mode |
| Customer | Segment performance, repeat customer rate |
| Product | Top 10 products by profit |
| Discount | Profit impact across discount bands |

## Tech Stack
- **SQL** (SQLite): Data validation, cleaning, KPI extraction
- **Python**: Pandas, NumPy, matplotlib, openpyxl
- **Excel**: Multi-sheet KPI dashboard

## Skills Demonstrated
- Data validation and quality controls
- ETL pipeline engineering
- SQL querying (JOINs, GROUP BY, aggregations, CASE statements)
- KPI tracking and operational reporting
- Anomaly detection and root-cause analysis
