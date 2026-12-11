# Trade Settlement Glossary for BankInsight Advisor

Status: DRAFT. Based on banking_operations_01.csv. Column meanings marked
"(interpretation)" are to be confirmed with the mentor.

## Trade
One buy or sell of a security (a share, bond or ETF). Each row in the
dataset is one trade, identified by trade_id.

## Trade Date
The day the trade was agreed (column trade_date). The data covers
1 January 2021 to 28 December 2024.

## Trade Direction
Whether the bank bought or sold the security (column trade_direction:
Buy or Sell).

## Trade Value
The value of the trade in US dollars (column trade_value_usd), whatever
the settlement currency is.

## Settlement
The final exchange of the security and the money, which completes a
trade. The seller delivers the security and the buyer pays the cash.

## Settlement Cycle (T+1, T+2, T+3)
The number of days after the trade date by which settlement is due
(column days_to_settlement, with values 1 to 3). T+2 means two days
after the trade date.

## Days Remaining to Settlement
How many days are left until the settlement deadline for a trade
(column days_remaining_to_settlement, values 0 to 3).

## Settlement Failure (Fail)
A trade that did not settle on time. In the dataset, settlement_failed
is 1 for a failed trade and 0 for a trade that settled (interpretation).

## Settlement Failure Rate
The share of trades that failed: failed trades divided by total trades,
as a percentage. Overall, about 21.6 percent of trades in the dataset
failed. When asked for a failure rate by a group (market, asset class,
counterparty type), calculate failed divided by total within that group.

## Settlement Market
The exchange or market where the trade settles (column settlement_market):
LSE (London), NYSE / NASDAQ (US), Euronext (Europe), Tokyo / Osaka (Japan),
Hong Kong (HKEX), Singapore (SGX) and Emerging Markets (Other).

## Settlement Currency
The currency the trade settles in (column settlement_currency): USD, EUR,
GBP, JPY, HKD, SGD or Other.

## Market Settlement Efficiency
The percentage of trades that settle on time in that market, as given in
the data (column market_settlement_efficiency_pct, roughly 86 to 100)
(interpretation).

## Asset Class
The kind of security traded (column asset_class): Equity Ordinary Share,
Equity ETF, Equity Preference / ADR / GDR, Fixed Income Government Bond,
Fixed Income Corporate Bond, and Structured / Other.

## Security Liquidity Class
How easily the security can be bought or sold (column
security_liquidity_class): High, Medium, Low or Illiquid. Less liquid
securities are usually harder to settle.

## Counterparty
The other party to the trade.

## Counterparty Type
The kind of counterparty (column counterparty_type): Institutional Client,
Prime Broker, Market Maker, Retail Broker / Custodian or CCP-Cleared.

## CCP (Central Counterparty)
A clearing house that stands between buyer and seller and guarantees the
trade. "CCP-Cleared" trades go through a CCP.

## Counterparty Region
The region the counterparty is in (column counterparty_country_region):
United States, Western Europe, United Kingdom, Asia-Pacific (Developed),
Middle East or Emerging