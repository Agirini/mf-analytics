import requests, pandas as pd
from pathlib import Path

OUT = Path("data/raw"); OUT.mkdir(parents=True, exist_ok=True)

SCHEMES = {
    125497: "HDFC_Top_100_Direct",
    119551: "SBI_Bluechip",
    120503: "ICICI_Bluechip",
    118632: "Nippon_Large_Cap",
    119092: "Axis_Bluechip",
    120841: "Kotak_Bluechip",
}

def fetch_nav(code, name):
    r = requests.get(f"https://api.mfapi.in/mf/{code}", timeout=30)
    r.raise_for_status()
    payload = r.json()
    df = pd.DataFrame(payload["data"])
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
    df["nav"] = pd.to_numeric(df["nav"])
    df["scheme_code"] = code
    df["scheme_name"] = payload["meta"].get("scheme_name", name)
    df = df.sort_values("date")
    df.to_csv(OUT / f"live_nav_{code}_{name}.csv", index=False)
    print(f"{name} ({code}): {len(df)} rows, latest {df.iloc[-1]['date'].date()} NAV {df.iloc[-1]['nav']}")

if __name__ == "__main__":
    for code, name in SCHEMES.items():
        try:
            fetch_nav(code, name)
        except Exception as e:
            print(f"FAILED {code}: {e}")