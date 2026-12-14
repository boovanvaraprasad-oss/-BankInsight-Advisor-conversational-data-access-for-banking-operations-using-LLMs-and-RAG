-- Creates the mart schema and the views the bot is allowed to query.
-- Safe to re-run: views are replaced, not duplicated.

CREATE SCHEMA IF NOT EXISTS mart;

-- 1. One row per trade, with date parts and a readable status added
CREATE OR REPLACE VIEW mart.v_trades AS
SELECT
    t.*,
    EXTRACT(YEAR FROM t.trade_date)::INTEGER    AS trade_year,
    EXTRACT(QUARTER FROM t.trade_date)::INTEGER AS trade_quarter,
    DATE_TRUNC('month', t.trade_date)::DATE     AS trade_month,
    CASE WHEN t.settlement_failed = 1 THEN 'Failed' ELSE 'Settled' END
                                                AS settlement_status
FROM raw.trades AS t;

-- 2. One row per month and settlement market
CREATE OR REPLACE VIEW mart.v_monthly_market_summary AS
SELECT
    DATE_TRUNC('month', trade_date)::DATE AS trade_month,
    settlement_market,
    COUNT(*)                              AS total_trades,
    SUM(settlement_failed)                AS failed_trades,
    ROUND(100.0 * SUM(settlement_failed) / COUNT(*), 2)
                                          AS failure_rate_pct,
    SUM(trade_value_usd)                  AS total_trade_value_usd
FROM raw.trades
GROUP BY DATE_TRUNC('month', trade_date), settlement_market;

-- 3. One row per counterparty type, settlement market and year
CREATE OR REPLACE VIEW mart.v_counterparty_summary AS
SELECT
    EXTRACT(YEAR FROM trade_date)::INTEGER AS trade_year,
    settlement_market,
    counterparty_type,
    COUNT(*)                               AS total_trades,
    SUM(settlement_failed)                 AS failed_trades,
    ROUND(100.0 * SUM(settlement_failed) / COUNT(*), 2)
                                           AS failure_rate_pct,
    SUM(trade_value_usd)                   AS total_trade_value_usd
FROM raw.trades
GROUP BY EXTRACT(YEAR FROM trade_date), settlement_market, counterparty_type;

-- 4. The latest trade date in the data (shown as the "as-of date")
CREATE OR REPLACE VIEW mart.v_data_as_of AS
SELECT MAX(trade_date) AS as_of_date
FROM raw.trades;