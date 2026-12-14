-- Creates the raw schema and the trades table for banking_operations_01.csv
-- Safe to re-run: it drops and recreates the table.

CREATE SCHEMA IF NOT EXISTS raw;

DROP TABLE IF EXISTS raw.trades;

CREATE TABLE raw.trades (
    trade_id                          TEXT PRIMARY KEY,
    trade_date                        DATE NOT NULL,
    days_to_settlement                SMALLINT,
    settlement_market                 TEXT,
    asset_class                       TEXT,
    trade_direction                   TEXT,
    trade_value_usd                   NUMERIC(18, 2),
    num_shares_or_units               INTEGER,
    settlement_currency               TEXT,
    counterparty_type                 TEXT,
    counterparty_country_region       TEXT,
    counterparty_fail_rate_12m_pct    NUMERIC(8, 2),
    is_existing_ssi_on_file           TEXT,
    pre_matching_status               TEXT,
    ssi_validated                     TEXT,
    custodian_instruction_sent        TEXT,
    securities_position_confirmed     TEXT,
    cash_funding_confirmed            TEXT,
    instruction_timeliness            TEXT,
    instruction_pending_days          SMALLINT,
    days_remaining_to_settlement      SMALLINT,
    security_liquidity_class          TEXT,
    is_new_issue_or_ipo               TEXT,
    has_corporate_action_pending      TEXT,
    market_settlement_efficiency_pct  NUMERIC(8, 2),
    fx_settlement_required            TEXT,
    is_cross_border                   TEXT,
    is_repo_or_sec_lending            TEXT,
    prior_fails_on_security_last_30d  SMALLINT,
    client_fail_rate_12m_pct          NUMERIC(8, 2),
    custodian_fail_rate_12m_pct       NUMERIC(8, 2),
    trade_size_vs_adv_pct             NUMERIC(8, 2),
    is_partial_fill                   TEXT,
    num_allocations                   SMALLINT,
    is_block_trade                    TEXT,
    settlement_failed                 SMALLINT NOT NULL CHECK (settlement_failed IN (0, 1))
);