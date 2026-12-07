"""Hyperliquid HIP-3 perps on private-company valuations: daily candles + hourly funding.

Run: python3 code/fetch_perps.py -> data/raw/hl/*.json, data/perps_daily.csv, data/perps_funding.csv
API: POST https://api.hyperliquid.xyz/info (public, no key).
"""
import json, pathlib, time, urllib.request
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw/hl"
URL = "https://api.hyperliquid.xyz/info"
COINS = ["vntl:ANTHROPIC", "vntl:OPENAI", "vntl:SPACEX", "xyz:ANT", "xyz:SPCX", "para:ANTH",
         "io:ANTH", "io:OAI", "xyz:SOFTBANK", "xyz:HOOD"]
T0 = int(pd.Timestamp("2025-01-01").timestamp() * 1000)


def post(body):
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    for k in range(5):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                out = json.loads(r.read()); time.sleep(0.25); return out
        except Exception as e:
            print("retry", body.get("type"), e); time.sleep(2 + 3 * k)
    raise RuntimeError(body)


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    now = int(time.time() * 1000)
    rows, frows = [], []
    for c in COINS:
        f = RAW / f"candles_{c.replace(':', '_')}.json"
        if not f.exists():
            f.write_text(json.dumps(post({"type": "candleSnapshot", "req": {"coin": c, "interval": "1d",
                                                                            "startTime": T0, "endTime": now}})))
        for k in json.loads(f.read_text()):
            rows.append((c, pd.to_datetime(k["t"], unit="ms").date(), float(k["o"]), float(k["h"]),
                         float(k["l"]), float(k["c"]), float(k["v"]), k["n"]))
        g = RAW / f"funding_{c.replace(':', '_')}.json"
        if not g.exists():
            allf, st = [], T0
            while True:
                b = post({"type": "fundingHistory", "coin": c, "startTime": st, "endTime": now})
                if not b: break
                allf += b
                last = b[-1]["time"]
                if len(b) < 400 or last <= st: break
                st = last + 1
            g.write_text(json.dumps(allf))
        for x in json.loads(g.read_text()):
            frows.append((c, pd.to_datetime(x["time"], unit="ms"), float(x["fundingRate"]), float(x["premium"])))
    d = pd.DataFrame(rows, columns=["coin", "date", "open", "high", "low", "close", "volume", "ntrades"])
    d.to_csv(ROOT / "data/perps_daily.csv", index=False)
    fd = pd.DataFrame(frows, columns=["coin", "time", "funding_rate", "premium"])
    fd.to_csv(ROOT / "data/perps_funding.csv", index=False)
    print(d.groupby("coin").agg(first=("date", "min"), last=("date", "max"), n=("date", "count"),
                                c_first=("close", "first"), c_last=("close", "last"), c_max=("close", "max")))
    print(fd.groupby("coin").agg(first=("time", "min"), last=("time", "max"), n=("time", "count"),
                                 mean_rate=("funding_rate", "mean")))


if __name__ == "__main__":
    main()
