# Data Dictionary

Source files are in `data/raw/`, cleaned copies in `data/processed/`, and loaded tables in `bluestock_mf.db`.


## dim_fund  (source: `01_fund_master.csv`, 40 rows)

| Column | Data type | Business definition |
|---|---|---|
| amfi_code | int64 | Unique AMFI scheme ID; join key across datasets |
| fund_house | object | Asset management company (AMC) |
| scheme_name | object | Full scheme name incl. plan and option |
| category | object | Broad asset class (Equity/Debt) |
| sub_category | object | SEBI sub-category (Large Cap, Gilt, ...) |
| plan | object | Regular or Direct plan |
| launch_date | object | Scheme launch date |
| benchmark | object | Benchmark index of the scheme |
| expense_ratio_pct | float64 | Annual fund charge as % of AUM |
| exit_load_pct | float64 | Fee on early redemption (%) |
| min_sip_amount | int64 | Minimum SIP instalment (INR) |
| min_lumpsum_amount | int64 | Minimum one-time investment (INR) |
| fund_manager | object | Lead fund manager |
| risk_category | object | Risk level (Low to Very High) |
| sebi_category_code | object | SEBI category code |

## fact_nav  (source: `02_nav_history.csv`, 64320 rows)

| Column | Data type | Business definition |
|---|---|---|
| amfi_code | int64 | Unique AMFI scheme ID; join key across datasets |
| date | object | Calendar date (YYYY-MM-DD) |
| nav | float64 | Net Asset Value per unit (INR) |
| is_filled | int64 | 1 = NAV forward-filled for weekend/holiday, 0 = original |

## fact_aum  (source: `03_aum_by_fund_house.csv`, 90 rows)

| Column | Data type | Business definition |
|---|---|---|
| date | object | Calendar date (YYYY-MM-DD) |
| fund_house | object | Asset management company (AMC) |
| aum_lakh_crore | float64 | Assets under management, INR lakh crore |
| aum_crore | int64 | Assets under management, INR crore |
| num_schemes | int64 | Number of schemes of the fund house |

## sip_inflows  (source: `04_monthly_sip_inflows.csv`, 48 rows)

| Column | Data type | Business definition |
|---|---|---|
| month | object | Month (YYYY-MM) |
| sip_inflow_crore | int64 | Monthly SIP collections, INR crore |
| active_sip_accounts_crore | float64 | Active SIP accounts, crore |
| new_sip_accounts_lakh | float64 | New SIP accounts in month, lakh |
| sip_aum_lakh_crore | float64 | AUM held via SIPs, INR lakh crore |
| yoy_growth_pct | float64 | Year-on-year growth of SIP inflow (%) |

## category_inflows  (source: `05_category_inflows.csv`, 144 rows)

| Column | Data type | Business definition |
|---|---|---|
| month | object | Month (YYYY-MM) |
| category | object | Broad asset class (Equity/Debt) |
| net_inflow_crore | float64 | Net inflow (inflow - outflow), INR crore |

## folio_count  (source: `06_industry_folio_count.csv`, 21 rows)

| Column | Data type | Business definition |
|---|---|---|
| month | object | Month (YYYY-MM) |
| total_folios_crore | float64 | Total investor folios, crore |
| equity_folios_crore | float64 | Equity folios, crore |
| debt_folios_crore | float64 | Debt folios, crore |
| hybrid_folios_crore | float64 | Hybrid folios, crore |
| others_folios_crore | float64 | Other folios, crore |

## fact_performance  (source: `07_scheme_performance.csv`, 40 rows)

| Column | Data type | Business definition |
|---|---|---|
| amfi_code | int64 | Unique AMFI scheme ID; join key across datasets |
| scheme_name | object | Full scheme name incl. plan and option |
| fund_house | object | Asset management company (AMC) |
| category | object | Broad asset class (Equity/Debt) |
| plan | object | Regular or Direct plan |
| return_1yr_pct | float64 | 1-year return (%) |
| return_3yr_pct | float64 | 3-year annualised return (%) |
| return_5yr_pct | float64 | 5-year annualised return (%) |
| benchmark_3yr_pct | float64 | Benchmark 3-year return (%) |
| alpha | float64 | Return above benchmark after risk adjustment |
| beta | float64 | Sensitivity to market movements |
| sharpe_ratio | float64 | Return per unit of total risk |
| sortino_ratio | float64 | Return per unit of downside risk |
| std_dev_ann_pct | float64 | Annualised volatility (%) |
| max_drawdown_pct | float64 | Largest peak-to-trough fall (%) |
| aum_crore | int64 | Assets under management, INR crore |
| expense_ratio_pct | float64 | Annual fund charge as % of AUM |
| morningstar_rating | int64 | Morningstar star rating (1-5) |
| risk_grade | object | Risk grade label |
| anomaly_flag | float64 | Data-quality flags added in Day 2 cleaning |

## fact_transactions  (source: `08_investor_transactions.csv`, 32778 rows)

| Column | Data type | Business definition |
|---|---|---|
| investor_id | object | Anonymised investor ID |
| transaction_date | object | Transaction date |
| amfi_code | int64 | Unique AMFI scheme ID; join key across datasets |
| transaction_type | object | SIP, Lumpsum or Redemption |
| amount_inr | int64 | Transaction amount (INR) |
| state | object | Investor state |
| city | object | Investor city |
| city_tier | object | T30 (top 30 cities) or B30 |
| age_group | object | Investor age band |
| gender | object | Investor gender |
| annual_income_lakh | float64 | Annual income, INR lakh |
| payment_mode | object | UPI, Net Banking, Cheque, Mandate, ... |
| kyc_status | object | KYC state (Verified/Pending/...) |

## portfolio_holdings  (source: `09_portfolio_holdings.csv`, 322 rows)

| Column | Data type | Business definition |
|---|---|---|
| amfi_code | int64 | Unique AMFI scheme ID; join key across datasets |
| stock_symbol | object | NSE stock ticker |
| stock_name | object | Company name |
| sector | object | Industry sector |
| weight_pct | float64 | Weight of stock in portfolio (%) |
| market_value_cr | float64 | Market value of holding, INR crore |
| current_price_inr | float64 | Stock price (INR) |
| portfolio_date | object | Holdings snapshot date |

## benchmark_indices  (source: `10_benchmark_indices.csv`, 8050 rows)

| Column | Data type | Business definition |
|---|---|---|
| date | object | Calendar date (YYYY-MM-DD) |
| index_name | object | Benchmark index name |
| close_value | float64 | Index closing value |

## dim_date

Generated calendar table: date_id (YYYYMMDD), full_date, year, quarter, month, month_name, day_of_week, is_weekend.