"""Scoop check (2026-12-04): Crossref SSRN prefix 10.2139, all Crossref, arXiv; 2025+.
Run: python3 -I scoop_check.py > output/scoop_raw.txt"""
import json, urllib.parse, urllib.request, time, re
UA = {"User-Agent": "research-pilot/0.1"}
Q = ["closed-end fund premium private companies", "Fundrise Innovation Fund VCX", "Destiny Tech100",
     "pre-IPO perpetual futures", "SpaceX IPO closed-end fund premium", "retail demand private AI exposure",
     "look-through net asset value private holdings", "retail access private markets interval fund premium",
     "Robinhood Ventures Fund", "OpenAI Anthropic valuation listed vehicle premium net asset value"]


def get(url, js=True):
    err = None
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                b = r.read(); return json.loads(b) if js else b.decode()
        except Exception as e:
            err = e; time.sleep(3)
    return {"error": str(err)}


for q in Q:
    qq = urllib.parse.quote(q)
    d = get(f"https://api.crossref.org/works?query.bibliographic={qq}&filter=prefix:10.2139,from-posted-date:2025-01-01&rows=10&select=DOI,title,posted")
    m = d.get("message", {})
    print(f"\n### CR SSRN: {q} ({m.get('total-results')}) {d.get('error','')}")
    for w in m.get("items", []): print(f"- {(w.get('posted') or {}).get('date-parts')} | {(w.get('title') or [''])[0]} | {w['DOI']}")
    d = get(f"https://api.crossref.org/works?query.bibliographic={qq}&filter=from-pub-date:2025-01-01&rows=8&select=DOI,title,published")
    m = d.get("message", {})
    print(f"### CR all: {q} {d.get('error','')}")
    for w in m.get("items", []): print(f"- {(w.get('published') or {}).get('date-parts')} | {(w.get('title') or [''])[0]} | {w['DOI']}")
    x = get("http://export.arxiv.org/api/query?search_query=" + urllib.parse.quote(" AND ".join("all:" + t for t in q.split()[:5]))
            + "&max_results=6&sortBy=relevance", js=False)
    if isinstance(x, str):
        ents = re.findall(r"<entry>.*?<published>(.*?)</published>.*?<title>(.*?)</title>", x, re.S)
        print(f"### arXiv: {q}"); [print(f"- {p[:10]} | {' '.join(t.split())}") for p, t in ents if p[:4] >= "2025"]
    time.sleep(1.5)

print("\n######## Liquid Claims on Illiquid Assets (10.2139/ssrn.6524419)")
d = get("https://api.crossref.org/works/10.2139/ssrn.6524419")
m = d.get("message", {})
print(json.dumps({k: m.get(k) for k in ["title", "author", "posted", "abstract", "URL"]}, indent=1)[:4000])
d = get("https://api.osf.io/v2/preprints/5897u_v1/")
a = d.get("data", {}).get("attributes", {})
print("OSF:", json.dumps({k: a.get(k) for k in ["title", "description", "date_published", "tags"]}, indent=1)[:4000], d.get("error", ""))
