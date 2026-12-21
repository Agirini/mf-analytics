import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, text

PROC = Path("data/processed")
engine = create_engine("sqlite:///bluestock_mf.db")

# 1. create tables from schema.sql
raw = engine.raw_connection()
raw.executescript(Path("sql/schema.sql").read_text(encoding="utf-8"))
raw.commit(); raw.close()

def rd(name): return pd.read_csv(PROC / f"{name}.csv")
def to_id(s): return pd.to_datetime(s).dt.strftime("%Y%m%d").astype(int)

fund = rd("01_fund_master")
nav  = rd("02_nav_history")
aum  = rd("03_aum_by_fund_house")
tx   = rd("08_investor_transactions")
perf = rd("07_scheme_performance")

nav["date_id"]  = to_id(nav["date"])
aum["date_id"]  = to_id(aum["date"])
tx["date_id"]   = to_id(tx["transaction_date"])

# 2. dim_date covers every date used anywhere
all_dates = pd.concat([pd.to_datetime(nav["date"]), pd.to_datetime(aum["date"]),
                       pd.to_datetime(tx["transaction_date"])]).drop_duplicates()
rng = pd.date_range(all_dates.min(), all_dates.max(), freq="D")
dd = pd.DataFrame({"full_date": rng.strftime("%Y-%m-%d")})
dd["date_id"] = rng.strftime("%Y%m%d").astype(int)
dd["year"], dd["quarter"], dd["month"] = rng.year, rng.quarter, rng.month
dd["month_name"], dd["day_of_week"] = rng.month_name(), rng.day_name()
dd["is_weekend"] = (rng.dayofweek >= 5).astype(int)

# orphan check: transaction codes not in fund_master
orphans = sorted(set(tx["amfi_code"]) - set(fund["amfi_code"]))
print(f"Transaction codes not in fund_master: {len(orphans)} {orphans[:10]}")
tx_orphan_rows = tx["amfi_code"].isin(orphans).sum()
tx = tx[~tx["amfi_code"].isin(orphans)]
print(f"Dropped {tx_orphan_rows} transaction rows with unknown amfi_code (foreign key)")

tables = {
    "dim_fund": fund,
    "dim_date": dd[["date_id", "full_date", "year", "quarter", "month", "month_name", "day_of_week", "is_weekend"]],
    "fact_nav": nav[["amfi_code", "date_id", "nav", "is_filled"]],
    "fact_transactions": tx[["investor_id", "date_id", "amfi_code", "transaction_type", "amount_inr", "state",
                             "city", "city_tier", "age_group", "gender", "annual_income_lakh",
                             "payment_mode", "kyc_status"]],
    "fact_performance": perf[["amfi_code", "return_1yr_pct", "return_3yr_pct", "return_5yr_pct",
                              "benchmark_3yr_pct", "alpha", "beta", "sharpe_ratio", "sortino_ratio",
                              "std_dev_ann_pct", "max_drawdown_pct", "aum_crore", "expense_ratio_pct",
                              "morningstar_rating", "risk_grade", "anomaly_flag"]],
    "fact_aum": aum[["date_id", "fund_house", "aum_lakh_crore", "aum_crore", "num_schemes"]],
}
# extra datasets: stored as plain tables
extra = {"sip_inflows": "04_monthly_sip_inflows", "category_inflows": "05_category_inflows",
         "folio_count": "06_industry_folio_count", "portfolio_holdings": "09_portfolio_holdings",
         "benchmark_indices": "10_benchmark_indices"}

expected = {}
for t, df in tables.items():
    df.to_sql(t, engine, if_exists="append", index=False, chunksize=5000)
    expected[t] = len(df)
for t, f in extra.items():
    df = rd(f)
    df.to_sql(t, engine, if_exists="replace", index=False)
    expected[t] = len(df)

# 3. verify row counts
print("\nROW COUNT CHECK")
with engine.connect() as c:
    for t, n in expected.items():
        got = c.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar()
        print(f"{t:20s} csv/df={n:>7}  db={got:>7}  {'OK' if n == got else 'MISMATCH'}")