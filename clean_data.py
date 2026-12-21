import pandas as pd, numpy as np
from pathlib import Path

RAW, PROC = Path("data/raw"), Path("data/processed")
PROC.mkdir(parents=True, exist_ok=True)
log = []

def note(msg):
    print(msg); log.append(msg)

# ---------- 02 nav_history ----------
nav = pd.read_csv(RAW / "02_nav_history.csv")
n0 = len(nav)
nav["date"] = pd.to_datetime(nav["date"], errors="coerce")
nav = nav.dropna(subset=["date"]).drop_duplicates(subset=["amfi_code", "date"])
nav["nav"] = pd.to_numeric(nav["nav"], errors="coerce")
nav.loc[nav["nav"] <= 0, "nav"] = np.nan          # invalid NAV -> treated as missing
nav = nav.sort_values(["amfi_code", "date"])

parts = []
for code, g in nav.groupby("amfi_code"):
    g = g.set_index("date")
    full = pd.date_range(g.index.min(), g.index.max(), freq="D")   # every calendar day
    g = g.reindex(full)
    g["is_filled"] = g["nav"].isna().astype(int)  # 1 = holiday/weekend/missing, filled
    g["nav"] = g["nav"].ffill()
    g["amfi_code"] = code
    parts.append(g.rename_axis("date").reset_index())
nav = pd.concat(parts).dropna(subset=["nav"])
nav = nav[["amfi_code", "date", "nav", "is_filled"]]
assert (nav["nav"] > 0).all()
note(f"nav_history: {n0} -> {len(nav)} rows | forward-filled days: {int(nav['is_filled'].sum())}")
nav["date"] = nav["date"].dt.strftime("%Y-%m-%d")
nav.to_csv(PROC / "02_nav_history.csv", index=False)

# ---------- 08 investor_transactions ----------
tx = pd.read_csv(RAW / "08_investor_transactions.csv")
n0 = len(tx)
tx = tx.drop_duplicates()
t = tx["transaction_type"].astype(str).str.strip().str.lower().str.replace(r"[\s_-]+", "", regex=True)
tx["transaction_type"] = t.map({
    "sip": "SIP", "lumpsum": "Lumpsum", "lump": "Lumpsum",
    "redemption": "Redemption", "redeem": "Redemption"})
bad_type = tx["transaction_type"].isna().sum()
tx["transaction_date"] = pd.to_datetime(tx["transaction_date"], errors="coerce")
bad_date = tx["transaction_date"].isna().sum()
tx["amount_inr"] = pd.to_numeric(tx["amount_inr"], errors="coerce")
bad_amt = (~(tx["amount_inr"] > 0)).sum()
tx["kyc_status"] = tx["kyc_status"].astype(str).str.strip().str.title()
note(f"transactions: dropped {bad_type} unknown types, {bad_date} bad dates, {bad_amt} amounts <= 0")
note("transactions kyc_status values: " + str(tx["kyc_status"].value_counts().to_dict()))
tx = tx.dropna(subset=["transaction_type", "transaction_date"])
tx = tx[tx["amount_inr"] > 0]
note(f"transactions: {n0} -> {len(tx)} rows")
tx["transaction_date"] = tx["transaction_date"].dt.strftime("%Y-%m-%d")
tx.to_csv(PROC / "08_investor_transactions.csv", index=False)

# ---------- 07 scheme_performance ----------
sp = pd.read_csv(RAW / "07_scheme_performance.csv").drop_duplicates()
num_cols = [c for c in sp.columns
            if c not in ("amfi_code", "scheme_name", "fund_house", "category", "plan", "risk_grade")]
for c in num_cols:
    sp[c] = pd.to_numeric(sp[c], errors="coerce")
flags = pd.Series("", index=sp.index)
flags[sp[num_cols].isna().any(axis=1)] += "non_numeric_or_null;"
flags[~sp["expense_ratio_pct"].between(0.1, 2.5)] += "expense_ratio_out_of_range;"
flags[sp["return_1yr_pct"].abs() > 100] += "extreme_1yr_return;"
sp["anomaly_flag"] = flags
note(f"scheme_performance: {len(sp)} rows, flagged {(flags != '').sum()}")
note("flagged rows:\n" + sp.loc[flags != "", ["amfi_code", "scheme_name", "expense_ratio_pct", "anomaly_flag"]].to_string())
sp.to_csv(PROC / "07_scheme_performance.csv", index=False)

# ---------- other 7 files ----------
DATE_COLS = {"01_fund_master": ["launch_date"], "03_aum_by_fund_house": ["date"],
             "10_benchmark_indices": ["date"], "09_portfolio_holdings": ["portfolio_date"]}
for name in ["01_fund_master", "03_aum_by_fund_house", "04_monthly_sip_inflows",
             "05_category_inflows", "06_industry_folio_count", "09_portfolio_holdings",
             "10_benchmark_indices"]:
    df = pd.read_csv(RAW / f"{name}.csv").drop_duplicates()
    for c in DATE_COLS.get(name, []):
        df[c] = pd.to_datetime(df[c], errors="coerce").dt.strftime("%Y-%m-%d")
    if name == "01_fund_master":
        df["sub_category"] = df["sub_category"].replace({"Index/ETF": "Index"})
    df.to_csv(PROC / f"{name}.csv", index=False)
    note(f"{name}: {len(df)} rows saved")

Path("reports/day2_cleaning_log.txt").write_text("\n".join(log), encoding="utf-8")
print("\nDone. 10 files in data/processed/")