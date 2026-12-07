"""Download SEC EDGAR filings for the listed private-company funds (no key).

Run: python3 code/fetch_sec.py -> data/raw/sec/<CIK>/<accession>_<doc>
Fetches NPORT-P (holdings XML), N-CSR/N-CSRS (annual/semi-annual reports, NAV per share),
424B3/424B5 (Destiny NAV supplements), 8-K, 10-Q, SC TO-I (tender offers). User-Agent from ~/.config/sec/ua (fallback "research-pilot/0.1");
sleeps 0.25 s between requests (SEC limit is 10/s; we stay under 5/s).
"""
import json, pathlib, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw/sec"
def _sec_user_agent():
    """SEC asks for a User-Agent with a contact. Read it from ~/.config/sec/ua (first line); never printed."""
    p = pathlib.Path.home() / ".config/sec/ua"
    try:
        line = p.read_text().splitlines()[0].strip()
        return line or "research-pilot/0.1"
    except (OSError, IndexError):
        return "research-pilot/0.1"


UA = {"User-Agent": _sec_user_agent()}
CIKS = {"VCX": 1867090, "DXYZ": 1843974, "RVI": 2085091, "RVII": 2131040}
FORMS = {"NPORT-P", "NPORT-P/A", "N-CSR", "N-CSRS", "N-CSR/A", "N-CSRS/A", "424B3", "424B5", "8-K",
         "10-Q", "10-K", "SC TO-I", "424B1", "424B2"}


def get(url, path):
    if path.exists() and path.stat().st_size > 200:
        return path.read_bytes()
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                b = r.read(); path.write_bytes(b); time.sleep(0.25); return b
        except Exception as e:
            print("retry", url, e); time.sleep(2 + 3 * k)
    print("FAILED", url)


def main():
    idx = []
    for fund, cik in CIKS.items():
        d = RAW / str(cik); d.mkdir(parents=True, exist_ok=True)
        sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json", RAW / f"sub_{cik}.json"))
        r = sub["filings"]["recent"]
        for i, form in enumerate(r["form"]):
            if form not in FORMS:
                continue
            acc = r["accessionNumber"][i]; nodash = acc.replace("-", "")
            doc = r["primaryDocument"][i]
            if form.startswith("NPORT"):
                doc = "primary_doc.xml"          # raw XML, not the XSL-rendered view
            url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{nodash}/{doc}"
            get(url, d / f"{acc}_{doc.replace('/', '_')}")
            idx.append({"fund": fund, "cik": cik, "form": form, "filed": r["filingDate"][i],
                        "period": r["reportDate"][i], "accession": acc, "file": f"{cik}/{acc}_{doc.replace('/', '_')}"})
    (RAW / "index.json").write_text(json.dumps(idx, indent=1))
    print(len(idx), "filings")


if __name__ == "__main__":
    main()
