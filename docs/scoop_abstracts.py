"""Fetch Crossref abstracts for the closest scoop hits. Run: python3 -I scoop_abstracts.py > output/scoop_abstracts.txt"""
import json, re, time, urllib.request
UA = {"User-Agent": "research-pilot/0.1"}
DOIS = ["10.2139/ssrn.6621378", "10.2139/ssrn.5381902", "10.2139/ssrn.5346980", "10.2139/ssrn.6682718",
        "10.64240/803bc03188", "10.2139/ssrn.6972818", "10.2139/ssrn.7442133", "10.2139/ssrn.6524419"]
for d in DOIS:
    try:
        with urllib.request.urlopen(urllib.request.Request("https://api.crossref.org/works/" + d, headers=UA), timeout=60) as r:
            m = json.loads(r.read())["message"]
        au = "; ".join(f"{a.get('given','')} {a.get('family','')}" for a in m.get("author", []))
        ab = re.sub("<[^>]+>", "", m.get("abstract", "(no abstract in Crossref)"))
        print(f"\n## {d}\n{(m.get('title') or [''])[0]}\n{au} | {m.get('posted', m.get('published', {})).get('date-parts')}\n{ab}")
    except Exception as e:
        print(f"\n## {d} ERROR {e}")
    time.sleep(1)
