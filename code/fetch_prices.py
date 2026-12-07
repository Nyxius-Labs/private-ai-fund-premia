"""Download daily prices from Yahoo Finance's public chart endpoint (no key).

Run: python3 code/fetch_prices.py   -> data/raw/yahoo/<TICKER>.json, data/prices.csv
"""
import json, pathlib, time, urllib.request
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw/yahoo"
UA = {"User-Agent": "Mozilla/5.0 (research-pilot/0.1)"}
FUNDS = ["VCX", "DXYZ", "RVI", "RVII", "XOVR", "9984.T"]
LISTED_TARGETS = ["SPCX", "ANT"]   # SpaceX (IPO 2026-06-12) and Anthropic (IPO 2026-11-19)
CONTROLS = ["SPY", "QQQ", "IGV", "ARKK", "BIZD", "NUV", "NEA", "PDI", "ARM", "HOOD", "BTC-USD", "JPY=X"]
P1, P2 = 1672531200, int(time.time())   # 2023-01-01 to now


def get(t):
    path = RAW / f"{t}.json"
    if path.exists() and path.stat().st_size > 500:
        return json.loads(path.read_text())
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1={P1}&period2={P2}"
           "&interval=1d&events=div%2Csplit")
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                b = r.read(); path.write_bytes(b); time.sleep(0.4); return json.loads(b)
        except Exception as e:
            print("retry", t, e); time.sleep(2 + 3 * k)
    print("FAILED", t)


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    rows = []
    for t in FUNDS + LISTED_TARGETS + CONTROLS:
        j = get(t)
        if not j or not j["chart"]["result"]:
            print("no data", t); continue
        r = j["chart"]["result"][0]
        q = r["indicators"]["quote"][0]
        adj = r["indicators"].get("adjclose", [{}])[0].get("adjclose", q["close"])
        tz = r["meta"].get("exchangeTimezoneName", "America/New_York")
        dates = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(tz).date
        for d, c, a, v, h in zip(dates, q["close"], adj, q["volume"], q["high"]):
            if c is not None:
                rows.append((t, d, c, a, v, h))
    df = pd.DataFrame(rows, columns=["ticker", "date", "close", "adjclose", "volume", "high"])
    df.to_csv(ROOT / "data/prices.csv", index=False)
    print(df.groupby("ticker").date.agg(["min", "max", "count"]))
    (RAW / "DOWNLOADED_AT.txt").write_text(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))


if __name__ == "__main__":
    main()
