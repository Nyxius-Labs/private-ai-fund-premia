"""Parse top-holding weights from Wayback captures of destiny.xyz/tech100.

Run: python3 code/parse_wayback.py -> data/holdings_destiny_wayback.csv
Reads the "Summary of Portfolio Economic Exposure" table (top holdings, % of the investment portfolio)
and the as-of date printed under it.
"""
import csv, html, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "data/raw/wayback/destiny_tech100"
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"


def main():
    out = []
    for f in sorted(D.glob("*.html")):
        s = html.unescape(f.read_text(errors="ignore"))
        t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s, flags=re.S)
        t = re.sub(r"<[^>]+>", " ", t); t = re.sub(r"\s+", " ", t)
        i = t.find("Summary of Portfolio Economic Exposure")
        j = t.find("Summary of Economic Exposure")          # page layout used from mid-2026
        if i >= 0:
            seg = t[i + 38:i + 1500]
            pairs = re.findall(r"([A-Z][A-Za-z0-9 .&'-]{1,30}?)[¹²³]? (\d{1,2}\.\d)%", seg)
            a = re.search(r"(?:portfolio as of|holdings as of) (" + MONTHS + r") (\d{1,2}), (\d{4})", t)
        elif j >= 0:
            seg = t[j:j + 1500]
            pairs = re.findall(r"\d\d ([A-Z][A-Za-z0-9 .&'-]{1,30}?)[¹²³]? ↗ [A-Za-z &]+? (\d{1,2}\.\d) %", seg)
            a = re.search(r"As of (" + MONTHS + r") (\d{1,2}), (\d{4}) › Current Portfolio", t)
        else:
            continue
        asof = f"{a.group(1)} {a.group(2)} {a.group(3)}" if a else ""
        for name, w in pairs:
            out.append({"capture": f.stem, "asof": asof, "company": name.strip(), "weight_pct_portfolio": w})
    with open(ROOT / "data/holdings_destiny_wayback.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(out[0])); wr.writeheader(); wr.writerows(out)
    seen = {}
    for r in out:
        seen.setdefault((r["asof"], r["company"]), (r["capture"], r["weight_pct_portfolio"]))
    for k, v in sorted(seen.items(), key=lambda x: x[1][0]):
        if k[1] in ("Anthropic", "SpaceX", "OpenAI", "xAI", "Databricks"):
            print(k, v)


if __name__ == "__main__":
    main()
