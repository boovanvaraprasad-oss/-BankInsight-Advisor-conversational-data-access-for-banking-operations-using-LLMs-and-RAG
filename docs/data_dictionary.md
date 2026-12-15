# Data Dictionary for BankInsight Advisor

Status: DRAFT. Based on banking_operations_01.csv (securities trade settlement data,
1 January 2021 to 28 December 2024, 159,777 trades). Descriptions marked
"(interpretation)" are to be confirmed with the mentor.

The bot may query ONLY the four views in the `mart` schema. It must never query the
`raw` schema.

Conventions:
- Yes/No columns are stored as text with the values `Yes` and `No`.
- `settlement_failed` is 1 for a failed trade and 0 for a trade that settled, so
  `SUM(settlement_failed)` counts failed trades.
- Failure rate is always: failed trades divided by total trades, times 100.
  Never average rates that are already percentages.
- Relative time phrases (last quarter, this year) are measured from the as-of date in
  `mart.v_data_as_of`, not from today's date.

---

## View: mart.v_trades

Purpose: one row per trade. Use it for detailed filters and breakdowns by any trade,
counterparty, instruction or risk column.
Grain: one trade (trade_id is unique).
Rows: 159,777.

### Trade

| Column | Type | Meaning | Values / range |
|---|---|---|---|
| trade_id | text | Unique trade identifier | one per row |
| trade_date | date | Day the trade was agreed | 2021-01-01 to 2024-12-28 |
| trade_direction | text | Whether the bank bought or sold | Buy, Sell |
| trade_value_usd | numeric | Value of the trade in US dollars | about 1,736 to 235,964,708 |
| num_shares_or_units | integer | Quantity traded | 2 to 101,259 |
| asset_class | text | Kind of security | Equity – ETF; Equity – Ordinary Share; Equity – Preference / ADR / GDR; Fixed Income – Corporate Bond; Fixed Income – Government Bond; Structured / Other |
| security_liquidity_class | text | How easily the security can be traded | High, Medium, Low, Illiquid |

### Settlement

| Column | Type | Meaning | Values / range |
|---|---|---|---|
| days_to_settlement | smallint | Settlement cycle in days after the trade date (T+1, T+2, T+3) | 1 to 3 |
| days_remaining_to_settlement | smallint | Days left until the settlement deadline | 0 to 3 |
| settlement_market | text | Market where the trade settles | Emerging Markets (Other); Euronext (Europe); Hong Kong (HKEX); LSE (London); NYSE / NASDAQ (US); Singapore (SGX); Tokyo / Osaka (Japan) |
| settlement_currency | text | Currency the trade settles in | EUR, GBP, HKD, JPY, SGD, USD, Other |
| market_settlement_efficiency_pct | numeric | Share of trades that settle on time in that market, as given in the data (interpretation) | 85.9 to 100.9 (a few values are slightly above 100) |
| settlement_failed | smallint | 1 if the trade failed to settle on time, 0 if it settled (interpretation) | 0, 1 |

### Counterparty

| Column | Type | Meaning | Values / range |
|---|---|---|---|
| counterparty_type | text | Kind of counterparty | CCP-Cleared; Institutional Client; Market Maker; Prime Broker; Retail Broker / Custodian |
| counterparty_country_region | text | Region the counterparty is in | Asia-Pacific (Developed); Emerging Markets; Middle East; United Kingdom; United States; Western Europe |
| counterparty_fail_rate_12m_pct | numeric | Percentage of this counterparty's trades that failed in the last 12 months | 0 to 60 |
| client_fail_rate_12m_pct | numeric | Same measure for the client | 0 to 65 |
| custodian_fail_rate_12m_pct | numeric | Same measure for the custodian | 0.1 to 50 |

### Instructions and checks

| Column | Type | Meaning | Values / range |
|---|---|---|---|
| pre_matching_status | text | Whether both sides' records of the trade agree before settlement | Matched, Partial Match, Unmatched |
| is_existing_ssi_on_file | text | Whether standing settlement instructions were already on file | Yes, No |
| ssi_validated | text | Whether the settlement instructions were checked as correct | Yes, No |
| custodian_instruction_sent | text | Whether the instruction was sent to the custodian | Yes, No |
| instruction_timeliness | text | Whether the instruction was sent in time | On Time; Late (same day); Very Late (after cutoff) |
| instruction_pending_days | smallint | Days the instruction has been pending | 1 to 5 |
| securities_position_confirmed | text | For sells, whether the securities to deliver are confirmed available | Confirmed, Not Confirmed, Not Applicable (Not Applicable for buys) |
| cash_funding_confirmed | text | For buys, whether the cash to pay is confirmed available | Confirmed, Not Confirmed, Not Applicable (Not Applicable for sells) |

### Risk flags

| Column | Type | Meaning | Values / range |
|---|---|---|---|
| is_new_issue_or_ipo | text | Newly issued security or IPO | Yes, No |
| has_corporate_action_pending | text | Pending issuer event (such as a dividend or split) | Yes, No |
| fx_settlement_required | text | A currency conversion is needed to settle | Yes, No |
| is_cross_border | text | Trade settled across countries | Yes, No |
| is_repo_or_sec_lending | text | Repurchase agreement or securities lending trade | Yes, No |
| prior_fails_on_security_last_30d | smallint | Failures on this security in the previous 30 days | 0 to 9 |
| trade_size_vs_adv_pct | numeric | Trade size as a percentage of the security's average daily volume | 0.1 to 500 |
| is_partial_fill | text | Only part of the order was executed | Yes, No |
| num_allocations | smallint | Number of ways the trade is split between accounts | 1 to 15 |
| is_block_trade | text | Very large trade | Yes, No |

### Derived columns added by the view

| Column | Type | Meaning | Values / range |
|---|---|---|---|
| trade_year | integer | Year of trade_date | 2021 to 2024 |
| trade_quarter | integer | Quarter of trade_date | 1 to 4 |
| trade_month | date | First day of the trade's month | 2021-01-01 to 2024-12-01 |
| settlement_status | text | Readable form of settlement_failed | Failed, Settled |

---

## View: mart.v_monthly_market_summary

Purpose: monthly totals per settlement market. Use it for trends over time and for
failure rates by market. It is faster and simpler than mart.v_trades for these.
Grain: one month and one settlement market.

| Column | Type | Meaning |
|---|---|---|
| trade_month | date | First day of the month |
| settlement_market | text | Settlement market (same values as above) |
| total_trades | bigint | Number of trades in that month and market |
| failed_trades | bigint | Number of failed trades |
| failure_rate_pct | numeric | Failed trades divided by total trades, times 100, for that row only |
| total_trade_value_usd | numeric | Sum of trade value in USD |

To combine several rows (for example a whole year), add up total_trades and
failed_trades first, then divide. Do not average failure_rate_pct.

---

## View: mart.v_counterparty_summary

Purpose: yearly totals per settlement market and counterparty type. Use it for
questions about counterparty types.
Grain: one year, settlement market and counterparty type.

| Column | Type | Meaning |
|---|---|---|
| trade_year | integer | Year |
| settlement_market | text | Settlement market |
| counterparty_type | text | Counterparty type (same values as above) |
| total_trades | bigint | Number of trades |
| failed_trades | bigint | Number of failed trades |
| failure_rate_pct | numeric | Failed trades divided by total trades, times 100, for that row only |
| total_trade_value_usd | numeric | Sum of trade value in USD |

---

## View: mart.v_data_as_of

Purpose: the date the data runs up to. Shown with every answer.
Grain: one row.

| Column | Type | Meaning |
|---|---|---|
| as_of_date | date | Latest trade date in the data (2024-12-28) |

---

## What the data does NOT contain

Deposits, loans, NPA, branches, customers, accounts, interest rates, profit or revenue.
Questions about these must be answered with: "This dataset covers securities trade
settlement only."