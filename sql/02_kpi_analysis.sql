-- ============================================================
-- 02_kpi_analysis.sql
-- Sales & Operations Data Quality Analysis
-- Step 2: Extract business KPIs from cleaned data
-- ============================================================

-- ── 1. TOTAL SALES & PROFIT BY REGION ─────────────────────
SELECT 
    region,
    COUNT(*)                        AS total_orders,
    ROUND(SUM(sales), 2)            AS total_sales,
    ROUND(SUM(profit), 2)           AS total_profit,
    ROUND(AVG(sales), 2)            AS avg_order_value,
    ROUND(SUM(profit) * 100.0 
          / SUM(sales), 2)          AS profit_margin_pct
FROM orders
WHERE sales > 0 AND sales IS NOT NULL
GROUP BY region
ORDER BY total_sales DESC;

-- ── 2. SALES & PROFIT BY CATEGORY ─────────────────────────
SELECT 
    category,
    COUNT(*)                        AS total_orders,
    ROUND(SUM(sales), 2)            AS total_sales,
    ROUND(SUM(profit), 2)           AS total_profit,
    ROUND(AVG(discount) * 100, 1)   AS avg_discount_pct,
    ROUND(SUM(profit) * 100.0 
          / SUM(sales), 2)          AS profit_margin_pct
FROM orders
WHERE sales > 0 AND sales IS NOT NULL
GROUP BY category
ORDER BY total_sales DESC;

-- ── 3. TOP 10 PRODUCTS BY PROFIT ──────────────────────────
SELECT 
    product_name,
    category,
    COUNT(*)                        AS times_ordered,
    ROUND(SUM(sales), 2)            AS total_sales,
    ROUND(SUM(profit), 2)           AS total_profit
FROM orders
WHERE sales > 0 AND profit IS NOT NULL
GROUP BY product_name, category
ORDER BY total_profit DESC
LIMIT 10;

-- ── 4. MONTHLY SALES TREND ────────────────────────────────
SELECT 
    strftime('%Y-%m', order_date)   AS month,
    COUNT(*)                        AS total_orders,
    ROUND(SUM(sales), 2)            AS monthly_sales,
    ROUND(SUM(profit), 2)           AS monthly_profit
FROM orders
WHERE sales > 0 AND order_date IS NOT NULL
GROUP BY month
ORDER BY month;

-- ── 5. AVERAGE DELIVERY DAYS BY SHIP MODE ─────────────────
SELECT 
    ship_mode,
    COUNT(*)                        AS total_shipments,
    ROUND(AVG(
        julianday(ship_date) - julianday(order_date)
    ), 1)                           AS avg_delivery_days,
    MIN(
        julianday(ship_date) - julianday(order_date)
    )                               AS min_days,
    MAX(
        julianday(ship_date) - julianday(order_date)
    )                               AS max_days
FROM orders
WHERE ship_date IS NOT NULL AND order_date IS NOT NULL
GROUP BY ship_mode
ORDER BY avg_delivery_days ASC;

-- ── 6. CUSTOMER SEGMENT PERFORMANCE ──────────────────────
SELECT 
    segment,
    COUNT(DISTINCT customer_id)     AS unique_customers,
    COUNT(*)                        AS total_orders,
    ROUND(SUM(sales), 2)            AS total_sales,
    ROUND(AVG(sales), 2)            AS avg_order_value,
    ROUND(SUM(profit), 2)           AS total_profit
FROM orders
WHERE sales > 0
GROUP BY segment
ORDER BY total_sales DESC;

-- ── 7. DISCOUNT IMPACT ON PROFIT ─────────────────────────
SELECT 
    CASE 
        WHEN discount = 0        THEN '0% - No Discount'
        WHEN discount <= 0.1     THEN '1–10%'
        WHEN discount <= 0.2     THEN '11–20%'
        WHEN discount <= 0.3     THEN '21–30%'
        ELSE                          '30%+ High Discount'
    END                             AS discount_band,
    COUNT(*)                        AS order_count,
    ROUND(AVG(profit), 2)           AS avg_profit,
    ROUND(SUM(profit), 2)           AS total_profit,
    ROUND(AVG(sales), 2)            AS avg_sales
FROM orders
WHERE sales > 0 AND discount IS NOT NULL
GROUP BY discount_band
ORDER BY discount_band;

-- ── 8. REGION × CATEGORY CROSS-ANALYSIS ──────────────────
SELECT 
    region,
    category,
    ROUND(SUM(sales), 2)            AS total_sales,
    ROUND(SUM(profit), 2)           AS total_profit,
    ROUND(SUM(profit) * 100.0 
          / SUM(sales), 2)          AS margin_pct
FROM orders
WHERE sales > 0
GROUP BY region, category
ORDER BY region, total_sales DESC;
