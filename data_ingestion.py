import pandas as pd
from pathlib import Path

RAW = Path("data/raw")
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 50)

def find_col(df, *keywords):
    """Return first column whose name contains any keyword."""
    for c in df.columns:
        if any(k in c.lower() for k in keywords):
            return c
    return None

# ---------- 1. Load all CSVs ----------
datasets = {}
for f in sorted(RAW.glob("[0-9][0-9]_*.csv")):
    df = pd.read_csv(f)
    datasets[f.stem] = df
    print("=" * 80)
    print(f"{f.name}  |  shape = {df.shape}")
    print("-- dtypes --"); print(df.dtypes)
    print("-- head --");   print(df.head())
    # anomaly checks
    nulls = df.isnull().sum(); nulls = nulls[nulls > 0]
    print(f"-- anomalies -- duplicates: {df.duplicated().sum()} | "
          f"columns with nulls: {nulls.to_dict() if len(nulls) else 'none'}")

# ---------- 2. Explore fund master ----------
fm = datasets["01_fund_master"]
print("\n" + "=" * 80 + "\nFUND MASTER EXPLORATION")
print("Columns:", list(fm.columns))
for label, kws in [("Fund houses", ("fund_house", "amc")),
                   ("Categories", ("category",)),
                   ("Sub-categories", ("sub_cat", "subcat")),
                   ("Risk grades", ("risk",))]:
    col = find_col(fm, *kws)
    if col:
        print(f"\n{label} [{col}] ({fm[col].nunique()} unique):")
        print(sorted(fm[col].dropna().unique()))

# ---------- 3. Validate AMFI codes ----------
nav = datasets.get("02_nav_history")
if nav is None:
    print("\n02_nav_history.csv not found in data/raw - add it and rerun.")
else:
    fm_code = find_col(fm, "amfi", "scheme_code")
    nav_code = find_col(nav, "amfi", "scheme_code")
    fm_codes, nav_codes = set(fm[fm_code]), set(nav[nav_code])
    missing = fm_codes - nav_codes
    print("\n" + "=" * 80 + "\nAMFI VALIDATION")
    print(f"fund_master codes: {len(fm_codes)} | nav_history codes: {len(nav_codes)}")
    print(f"Missing from nav_history: {len(missing)} -> {sorted(missing)}")
    print("PASS" if not missing else "FAIL")