"""Wayback Machine snapshots of fund web pages (holdings / NAV disclosures).

Run: python3 code/fetch_wayback.py -> data/raw/wayback/<site>/<timestamp>.html
Lists distinct captures with the CDX API (collapse=digest), then downloads each raw capture (id_ suffix).
"""
import json, pathlib, time, urllib.parse, urllib.request, gzip, zlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw/wayback"
UA = {"User-Agent": "research-pilot/0.1", "Accept-Encoding": "gzip"}
PAGES = {"destiny_tech100": "destiny.xyz/tech100",
         "fundrise_vcx": "fundrise.com/vcx",
         "robinhood_rvi": "robinhood.com/us/en/ventures/rvi/",
         "robinhood_rvii": "robinhood.com/us/en/ventures/rvii/"}


def get(url):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                b = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    b = gzip.decompress(b)
                time.sleep(1.0); return b
        except Exception as e:
            print("retry", url[:100], e); time.sleep(3 + 5 * k)
    return None


def main():
    for name, u in PAGES.items():
        d = RAW / name; d.mkdir(parents=True, exist_ok=True)
        cdx = get(f"http://web.archive.org/cdx/search/cdx?url={urllib.parse.quote(u)}&output=json&from=2024"
                  "&filter=statuscode:200&collapse=digest")
        rows = json.loads(cdx)[1:] if cdx else []
        (d / "cdx.json").write_text(json.dumps(rows))
        for r in rows:
            ts = r[1]; f = d / f"{ts}.html"
            if f.exists() and f.stat().st_size > 1000:
                continue
            b = get(f"http://web.archive.org/web/{ts}id_/{r[2]}")
            if b and b[:4] == b"\x28\xb5\x2f\xfd":   # zstd: skip (no decoder in stdlib)
                print("zstd capture skipped", ts); continue
            if b: f.write_bytes(b)
        print(name, len(rows), "captures")


if __name__ == "__main__":
    main()
