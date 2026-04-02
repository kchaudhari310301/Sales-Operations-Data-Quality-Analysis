-- ============================================================
-- 03_data_cleaning.sql
-- Sales & Operations Data Quality Analysis
-- Step 3: Clean raw data and create a validated clean table
-- ============================================================

-- ── 1. CREATE CLEAN TABLE FROM RAW ────────────────────────
CREATE TABLE IF NOT EXISTS orders_clean AS
SELECT *
FROM orders
WHERE 
    sales       IS NOT NULL         -- remove null sales
    AND profit  IS NOT NULL         -- remove null profit
    AND sales   > 0                 -- remove negative/zero sales
    AND ship_date >= order_date     -- remove date integrity errors
    AND discount BETWEEN 0 AND 1    -- remove invalid discounts
    AND customer_id IS NOT NULL     -- remove missing customers
    AND region  IS NOT NULL;        -- remove missing region

-- ── 2. REMOVE DUPLICATE ORDER IDs (keep first occurrence) ─
DELETE FROM orders_clean
WHERE rowid NOT IN (
    SELECT MIN(rowid)
    FROM orders_clean
    GROUP BY order_id
);

-- ── 3. VERIFY CLEAN TABLE RECORD COUNT ────────────────────
SELECT 
    (SELECT COUNT(*) FROM orders)       AS raw_records,
    (SELECT COUNT(*) FROM orders_clean) AS clean_records,
    (SELECT COUNT(*) FROM orders) 
    - (SELECT COUNT(*) FROM orders_clean) AS records_removed;

-- ── 4. FINAL DATA QUALITY SCORECARD (clean table) ─────────
SELECT 
    COUNT(*)                                            AS total_records,
    SUM(CASE WHEN sales IS NULL THEN 1 ELSE 0 END)     AS null_sales,
    SUM(CASE WHEN profit IS NULL THEN 1 ELSE 0 END)    AS null_profit,
    SUM(CASE WHEN sales <= 0 THEN 1 ELSE 0 END)        AS negative_sales,
    SUM(CASE WHEN ship_date < order_date THEN 1 ELSE 0 END) AS date_errors,
    '0 issues expected'                                 AS status
FROM orders_clean;
