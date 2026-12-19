# Day 1 Data Quality Summary

## 1. Datasets loaded (10)

| File | Rows | Cols | Notes |
|---|---|---|---|
| 01_fund_master | 40 | 15 | 40 schemes, 10 fund houses |
| 02_nav_history | 46,000 | 3 | 40 schemes x 1,150 trading days, from 2022-01-03 |
| 03_aum_by_fund_house | 90 | 5 | 10 fund houses x 9 dates, from 2022-03-31 |
| 04_monthly_sip_inflows | 48 | 6 | Monthly, from 2022-01 |
| 05_category_inflows | 144 | 3 | Category x month, from 2024-04 |
| 06_industry_folio_count | 21 | 6 | Quarterly, from 2022-01 |
| 07_scheme_performance | 40 | 19 | One row per scheme |
| 08_investor_transactions | 32,778 | 13 | From 2024-01-01 |
| 09_portfolio_holdings | 322 | 8 | Snapshot dated 2025-12-31 |
| 10_benchmark_indices | 8,050 | 3 | Daily index closes, from 2022-01-03 |

## 2. Anomalies found

- **Duplicates:** none in any of the 10 files.
- **Nulls:** only one column has them: `yoy_growth_pct` in 04_monthly_sip_inflows (12 nulls). These are the first 12 months of 2022, where year-on-year growth cannot be calculated. Expected, not an error.
- **Date columns stored as text:** all date columns (`date`, `month`, `launch_date`, `transaction_date`, `portfolio_date`) load as `object`. They must be converted with `pd.to_datetime` before analysis.
- **Overlapping sub-categories:** fund_master has both `Index` and `Index/ETF`. These likely need merging into one label.
- **Different time coverage:** NAV, benchmark, SIP and AUM data start in 2022. Category inflows start in 2024-04, transactions in 2024-01, and holdings are a single snapshot at 2025-12-31. Cross-dataset analysis must use the overlapping period only.
- **Portfolio holdings look inconsistent:** `current_price_inr` has implausible values (for example POWERGRID about 6,011 and GRASIM about 5,965), and `market_value_cr` does not scale with `weight_pct` (13.85% = 737 cr, but 11.19% = 89 cr). Treat prices and market value with caution.
- **Round risk values:** `std_dev_ann_pct` in 07_scheme_performance shows round category-level values (14.0, 25.0, 4.0), which suggests it is not calculated per scheme.
- **Transaction codes to verify:** 08_investor_transactions contains codes such as 148567 and 118636 that were not checked against fund_master. A follow-up join is needed.
- **KYC:** some transactions have `kyc_status = Pending`.
- **Live NAV code mismatch (5 of 6):** the scheme codes in the task brief do not match the fund names on mfapi.in. For example, 125497 returns SBI Small Cap Fund (not HDFC Top 100), 119092 returns HDFC Money Market Fund (not Axis Bluechip), and 120841 returns Quant Mid Cap (not Kotak Bluechip). Only Nippon Large Cap (118632) matched. `live_nav_fetch.py` now finds each fund by name and picks the Direct Growth plan. Bluechip funds were renamed to Large Cap under SEBI categorisation, so the script searches both names.
- **Live codes differ from `fund_master` codes:** the live NAV files use real AMFI codes, while the project CSVs use their own codes (for example 119551 is SBI Bluechip in `fund_master`). Do not join live NAV data to `nav_history` on code. Match on scheme name instead.

## 3. Fund master exploration

- **Fund houses (10):** Aditya Birla Sun Life MF, Axis Mutual Fund, DSP Mutual Fund, HDFC Mutual Fund, ICICI Prudential MF, Kotak Mahindra MF, Mirae Asset MF, Nippon India MF, SBI Mutual Fund, UTI Mutual Fund.
- **Categories (2):** Debt, Equity.
- **Sub-categories (12):** ELSS, Flexi Cap, Gilt, Index, Index/ETF, Large & Mid Cap, Large Cap, Liquid, Mid Cap, Short Duration, Small Cap, Value.
- **Risk grades (5):** Low, Moderate, Moderately High, High, Very High.

## 4. AMFI code validation

- fund_master codes: 40. nav_history codes: 40.
- Codes missing from nav_history: 0.
- **Result: PASS**

## 5. AMFI scheme code structure

The AMFI code is a unique 6-digit numeric ID for each scheme. Regular and Direct plans of the same fund have separate codes (for example SBI Bluechip Regular = 119551, Direct = 119552 in fund_master). The code does not encode fund house or category, so it works only as a join key across datasets and in the mfapi.in URL.

## 6. Live NAV fetch (mfapi.in)

| Label | Brief code | Code used | Fund returned | Latest NAV (2026-12-18) |
|---|---|---|---|---|
| HDFC Top 100 | 125497 | 119018 | HDFC Large Cap Fund - Direct Plan - Growth | 1298.817 |
| SBI Bluechip | 119551 | 119598 | SBI Large Cap Fund - Direct Plan - Growth | 109.9996 |
| ICICI Bluechip | 120503 | 120586 | ICICI Prudential Large Cap Fund (erstwhile Bluechip) - Direct Plan - Growth | 126.27 |
| Nippon Large Cap | 118632 | 118632 | Nippon India Large Cap Fund - Direct Plan - Growth | 108.0458 |
| Axis Bluechip | 119092 | 120465 | Axis Large Cap Fund - Direct Plan - Growth | 75.85 |
| Kotak Bluechip | 120841 | 120152 | Kotak Large Cap Fund - Direct Plan - Growth | 696.217 |

Raw files are saved as `data/raw/live_nav_<code>_<label>.csv`. Each has a `brief_code` column showing the code from the task brief.