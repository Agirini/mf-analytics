import pandas as pd
from pathlib import Path

DEF = {
 "amfi_code": "Unique AMFI scheme ID; join key across datasets",
 "fund_house": "Asset management company (AMC)", "scheme_name": "Full scheme name incl. plan and option",
 "category": "Broad asset class (Equity/Debt)", "sub_category": "SEBI sub-category (Large Cap, Gilt, ...)",
 "plan": "Regular or Direct plan", "launch_date": "Scheme launch date", "benchmark": "Benchmark index of the scheme",
 "expense_ratio_pct": "Annual fund charge as % of AUM", "exit_load_pct": "Fee on early redemption (%)",
 "min_sip_amount": "Minimum SIP instalment (INR)", "min_lumpsum_amount": "Minimum one-time investment (INR)",
 "fund_manager": "Lead fund manager", "risk_category": "Risk level (Low to Very High)",
 "sebi_category_code": "SEBI category code", "date": "Calendar date (YYYY-MM-DD)", "nav": "Net Asset Value per unit (INR)",
 "is_filled": "1 = NAV forward-filled for weekend/holiday, 0 = original",
 "aum_lakh_crore": "Assets under management, INR lakh crore", "aum_crore": "Assets under management, INR crore",
 "num_schemes": "Number of schemes of the fund house", "month": "Month (YYYY-MM)",
 "sip_inflow_crore": "Monthly SIP collections, INR crore", "active_sip_accounts_crore": "Active SIP accounts, crore",
 "new_sip_accounts_lakh": "New SIP accounts in month, lakh", "sip_aum_lakh_crore": "AUM held via SIPs, INR lakh crore",
 "yoy_growth_pct": "Year-on-year growth of SIP inflow (%)", "net_inflow_crore": "Net inflow (inflow - outflow), INR crore",
 "total_folios_crore": "Total investor folios, crore", "equity_folios_crore": "Equity folios, crore",
 "debt_folios_crore": "Debt folios, crore", "hybrid_folios_crore": "Hybrid folios, crore",
 "others_folios_crore": "Other folios, crore", "return_1yr_pct": "1-year return (%)", "return_3yr_pct": "3-year annualised return (%)",
 "return_5yr_pct": "5-year annualised return (%)", "benchmark_3yr_pct": "Benchmark 3-year return (%)",
 "alpha": "Return above benchmark after risk adjustment", "beta": "Sensitivity to market movements",
 "sharpe_ratio": "Return per unit of total risk", "sortino_ratio": "Return per unit of downside risk",
 "std_dev_ann_pct": "Annualised volatility (%)", "max_drawdown_pct": "Largest peak-to-trough fall (%)",
 "morningstar_rating": "Morningstar star rating (1-5)", "risk_grade": "Risk grade label", "anomaly_flag": "Data-quality flags added in Day 2 cleaning",
 "investor_id": "Anonymised investor ID", "transaction_date": "Transaction date", "transaction_type": "SIP, Lumpsum or Redemption",
 "amount_inr": "Transaction amount (INR)", "state": "Investor state", "city": "Investor city", "city_tier": "T30 (top 30 cities) or B30",
 "age_group": "Investor age band", "gender": "Investor gender", "annual_income_lakh": "Annual income, INR lakh",
 "payment_mode": "UPI, Net Banking, Cheque, Mandate, ...", "kyc_status": "KYC state (Verified/Pending/...)",
 "stock_symbol": "NSE stock ticker", "stock_name": "Company name", "sector": "Industry sector", "weight_pct": "Weight of stock in portfolio (%)",
 "market_value_cr": "Market value of holding, INR crore", "current_price_inr": "Stock price (INR)", "portfolio_date": "Holdings snapshot date",
 "index_name": "Benchmark index name", "close_value": "Index closing value", "date_id": "Date key, YYYYMMDD (links to dim_date)",
}
SRC = {"01_fund_master": "dim_fund", "02_nav_history": "fact_nav", "03_aum_by_fund_house": "fact_aum",
       "04_monthly_sip_inflows": "sip_inflows", "05_category_inflows": "category_inflows",
       "06_industry_folio_count": "folio_count", "07_scheme_performance": "fact_performance",
       "08_investor_transactions": "fact_transactions", "09_portfolio_holdings": "portfolio_holdings",
       "10_benchmark_indices": "benchmark_indices"}

out = ["# Data Dictionary\n", "Source files are in `data/raw/`, cleaned copies in `data/processed/`, "
       "and loaded tables in `bluestock_mf.db`.\n"]
for f, table in SRC.items():
    df = pd.read_csv(Path("data/processed") / f"{f}.csv")
    out += [f"\n## {table}  (source: `{f}.csv`, {len(df)} rows)\n",
            "| Column | Data type | Business definition |", "|---|---|---|"]
    for c in df.columns:
        out.append(f"| {c} | {df[c].dtype} | {DEF.get(c, 'TODO')} |")
out += ["\n## dim_date\n", "Generated calendar table: date_id (YYYYMMDD), full_date, year, quarter, month, month_name, day_of_week, is_weekend."]
Path("reports/data_dictionary.md").write_text("\n".join(out), encoding="utf-8")
print("Written reports/data_dictionary.md")