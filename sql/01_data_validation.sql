-- ============================================================
-- 01_data_validation.sql
-- Sales & Operations Data Quality Analysis
-- Step 1: Run all validation checks on raw data
-- ============================================================

-- ── 1. TOTAL RECORD COUNT ──────────────────────────────────
SELECT COUNT(*) AS total_records
FROM orders;

-- ── 2. NULL VALUE CHECK (per column) ──────────────────────
SELECT 
    'sales'       AS column_name, COUNT(*) AS null_count FROM orders WHERE sales IS NULL
UNION ALL
SELECT 
    'profit'      AS column_name, COUNT(*) AS null_count FROM orders WHERE profit IS NULL
UNION ALL
SELECT 
    'customer_id' AS column_name, COUNT(*) AS null_count FROM orders WHERE customer_id IS NULL
UNION ALL
SELECT 
    'region'      AS column_name, COUNT(*) AS null_count FROM orders WHERE region IS NULL
UNION ALL
SELECT 
    'order_date'  AS column_name, COUNT(*) AS null_count FROM orders WHERE order_date IS NULL;

-- ── 3. DUPLICATE ORDER ID CHECK ───────────────────────────
SELECT 
    order_id,
    COUNT(*) AS occurrences
FROM orders
GROUP BY order_id
HAVING COUNT(*) > 1
ORDER BY occurrences DESC;

-- ── 4. PRICING ANOMALY CHECK (negative or zero sales) ─────
SELECT 
    order_id,
    product_name,
    region,
    sales,
    profit
FROM orders
WHERE sales <= 0
ORDER BY sales ASC;

-- ── 5. SHIP DATE BEFORE ORDER DATE (date integrity) ───────
SELECT 
    order_id,
    order_date,
    ship_date
FROM orders
WHERE ship_date < order_date;

-- ── 6. INVALID DISCOUNT VALUES (outside 0–1 range) ────────
SELECT 
    order_id,
    discount
FROM orders
WHERE discount < 0 OR discount > 1;

-- ── 7. DATA QUALITY SUMMARY SCORECARD ─────────────────────
SELECT 
    COUNT(*)                                            AS total_records,
    SUM(CASE WHEN sales IS NULL THEN 1 ELSE 0 END)     AS null_sales,
    SUM(CASE WHEN profit IS NULL THEN 1 ELSE 0 END)    AS null_profit,
    SUM(CASE WHEN sales <= 0 THEN 1 ELSE 0 END)        AS negative_sales,
    SUM(CASE WHEN ship_date < order_date THEN 1 ELSE 0 END) AS date_errors,
    ROUND(
        100.0 * SUM(CASE WHEN sales IS NULL OR profit IS NULL OR sales <= 0 THEN 1 ELSE 0 END) 
        / COUNT(*), 2
    )                                                   AS error_rate_pct
FROM orders;
