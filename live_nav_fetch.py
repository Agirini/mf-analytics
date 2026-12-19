import requests, pandas as pd
from pathlib import Path

OUT = Path("data/raw"); OUT.mkdir(parents=True, exist_ok=True)
BAD = ["mid", "small", "multi", "etf", "index", "idcw", "dividend",
       "bonus", "banking", "debt", "elss", "flexi", "focused", "us ", "global"]

# brief = code given in the task brief (kept for the report only)
SCHEMES = {
    "HDFC_Top_100_Direct": dict(brief=125497, house="hdfc", any_of=["top 100", "large cap"],
                                queries=["HDFC Top 100", "HDFC Large Cap"]),
    "SBI_Bluechip":        dict(brief=119551, house="sbi", any_of=["bluechip", "large cap"],
                                queries=["SBI Bluechip", "SBI Large Cap"]),
    "ICICI_Bluechip":      dict(brief=120503, house="icici", any_of=["large cap", "bluechip"],
                                queries=["ICICI Prudential Large Cap", "ICICI Prudential Bluechip"]),
    "Nippon_Large_Cap":    dict(brief=118632, house="nippon", any_of=["large cap"],
                                queries=["Nippon India Large Cap"]),
    "Axis_Bluechip":       dict(brief=119092, house="axis", any_of=["bluechip", "large cap"],
                                queries=["Axis Bluechip", "Axis Large Cap"]),
    "Kotak_Bluechip":      dict(brief=120841, house="kotak", any_of=["bluechip", "large cap"],
                                queries=["Kotak Bluechip", "Kotak Large Cap"]),
}

def resolve(cfg):
    """Search mfapi.in by name; return (code, name) of the Direct Growth plan."""
    for q in cfg["queries"]:
        r = requests.get("https://api.mfapi.in/mf/search", params={"q": q}, timeout=30)
        r.raise_for_status()
        for x in r.json():
            n = x["schemeName"].lower()
            if (cfg["house"] in n and any(k in n for k in cfg["any_of"])
                    and "direct" in n and "growth" in n
                    and not any(b in n for b in BAD)):
                return int(x["schemeCode"]), x["schemeName"]
    return None, None

def fetch_nav(label, cfg):
    code, found_name = resolve(cfg)
    if code is None:
        print(f"NOT FOUND: {label} - search manually on mfapi.in")
        return
    r = requests.get(f"https://api.mfapi.in/mf/{code}", timeout=30)
    r.raise_for_status()
    payload = r.json()
    df = pd.DataFrame(payload["data"])
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
    df["nav"] = pd.to_numeric(df["nav"])
    df["scheme_code"] = code
    df["brief_code"] = cfg["brief"]
    df["scheme_name"] = payload["meta"].get("scheme_name", found_name)
    df = df.sort_values("date")
    df.to_csv(OUT / f"live_nav_{code}_{label}.csv", index=False)
    print(f"{label}: brief code {cfg['brief']} -> used {code} | {found_name}")
    print(f"   {len(df)} rows, latest {df.iloc[-1]['date'].date()} NAV {df.iloc[-1]['nav']}")

if __name__ == "__main__":
    for label, cfg in SCHEMES.items():
        try:
            fetch_nav(label, cfg)
        except Exception as e:
            print(f"FAILED {label}: {e}")