-- Hand-written SQL for the sample questions (PostgreSQL, mart views only)

-- Q1. How many trades are in the dataset in total?
SELECT COUNT(*) AS total_trades
FROM mart.v_trades;

-- Q2. What is the overall settlement failure rate?
SELECT ROUND(100.0 * SUM(settlement_failed) / COUNT(*), 2) AS failure_rate_pct
FROM mart.v_trades;

-- Q3. What is the total trade value in USD for 2024?
SELECT SUM(trade_value_usd) AS total_trade_value_usd_2024
FROM mart.v_trades
WHERE trade_year = 2024;

-- Q4. What is the settlement failure rate by settlement market?
-- Add up failed and total trades first, then divide (never average rates).
SELECT
    settlement_market,
    SUM(total_trades)  AS total_trades,
    SUM(failed_trades) AS failed_trades,
    ROUND(100.0 * SUM(failed_trades) / SUM(total_trades), 2) AS failure_rate_pct
FROM mart.v_monthly_market_summary
GROUP BY settlement_market
ORDER BY failure_rate_pct DESC;

-- Q5. Which counterparty type has the highest number of failed trades?
-- Shows every type, sorted from the most failures to the fewest.
SELECT
    counterparty_type,
    SUM(failed_trades) AS failed_trades
FROM mart.v_counterparty_summary
GROUP BY counterparty_type
ORDER BY failed_trades DESC;

-- Q6. How many trades and how much trade value are there for each asset class?
SELECT
    asset_class,
    COUNT(*)             AS total_trades,
    SUM(trade_value_usd) AS total_trade_value_usd
FROM mart.v_trades
GROUP BY asset_class
ORDER BY total_trades DESC;

-- Q7. How did the number of failed trades change month by month in 2024?
SELECT
    trade_month,
    SUM(failed_trades) AS failed_trades
FROM mart.v_monthly_market_summary
WHERE trade_month >= DATE '2024-01-01'
  AND trade_month <  DATE '2025-01-01'
GROUP BY trade_month
ORDER BY trade_month;

-- Q8. How does the failure rate differ by instruction timeliness?
-- Compares On Time, Late (same day) and Very Late (after cutoff).
SELECT
    instruction_timeliness,
    COUNT(*)               AS total_trades,
    SUM(settlement_failed) AS failed_trades,
    ROUND(100.0 * SUM(settlement_failed) / COUNT(*), 2) AS failure_rate_pct
FROM mart.v_trades
GROUP BY instruction_timeliness
ORDER BY failure_rate_pct DESC;

-- Q9. How many cross-border trades that needed FX settlement failed in 2024?
SELECT COUNT(*) AS failed_cross_border_fx_trades_2024
FROM mart.v_trades
WHERE trade_year = 2024
  AND is_cross_border = 'Yes'
  AND fx_settlement_required = 'Yes'
  AND settlement_failed = 1;

-- Q10. Which settlement market had the biggest increase in failure rate
--      in 2024 compared with 2023?
-- A positive change means the failure rate went up, a negative one means down.
WITH yearly AS (
    SELECT
        settlement_market,
        EXTRACT(YEAR FROM trade_month)::INTEGER AS trade_year,
        SUM(total_trades)  AS total_trades,
        SUM(failed_trades) AS failed_trades
    FROM mart.v_monthly_market_summary
    WHERE trade_month >= DATE '2023-01-01'
      AND trade_month <  DATE '2025-01-01'
    GROUP BY settlement_market, EXTRACT(YEAR FROM trade_month)
),
rates AS (
    SELECT
        settlement_market,
        trade_year,
        100.0 * failed_trades / total_trades AS failure_rate_pct
    FROM yearly
)
SELECT
    cur.settlement_market,
    ROUND(prev.failure_rate_pct, 2) AS failure_rate_2023,
    ROUND(cur.failure_rate_pct, 2)  AS failure_rate_2024,
    ROUND(cur.failure_rate_pct - prev.failure_rate_pct, 2) AS change_pct_points
FROM rates AS cur
JOIN rates AS prev
  ON cur.settlement_market = prev.settlement_market
 AND cur.trade_year = 2024
 AND prev.trade_year = 2023
ORDER BY change_pct_points DESC;