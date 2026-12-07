# What public markets paid for private AI

Listed funds that hold stakes in Anthropic, OpenAI and SpaceX (VCX, DXYZ, RVI, plus RVII as a fund with no AI lab), marked to market every day with Hyperliquid pre-IPO perps. The code scrapes prices, perps, NAVs and holdings, builds a daily look-through NAV for each fund, and backs out the Anthropic valuation implied by VCX's share price.

## Headline result

On 25 March 2026, VCX traded at 21 times its last published NAV ($18.26, as of 2 March). Backed out through its holdings, its price implied an Anthropic valuation of **$45.7 trillion**, when the Hyperliquid perp said **$0.6 trillion** (44 to 76 times across the input choices tested; about 16 times at the 59-day pre-IPO median). By 3 December 2026 all three AI funds traded 30% to 34% below NAV.

![VCX-implied Anthropic value vs the perp](figures/portfolio/fig1_headline_implied_anthropic.png)

When the US funds published higher NAVs, their prices did not rise on average: across 11 NAV releases, NAV rose 24.2% and prices fell 5.1% against QQQ. That mean is not unusual for these funds (random days are lower 11% of the time), and the response to the news part of NAV is not pinned down (slope 0.19, robust 95% interval −0.03 to +0.42). The UK trusts holding SpaceX do **not** show prices ignoring NAV: at two of the three, prices rose before the managers re-marked SpaceX (series in `data/uk_trusts_spacex.csv`, summary in `output/uk_summary.md`).

The full article is in [`writeup.md`](writeup.md). It was corrected on 7 December 2026 after an audit; see `rigor_report.md`.

## The model

```
LT_NAV(t)        = NAV(q) × [ 1 + Σ_lab w_lab × ( V_lab(t) / V_lab(q) − 1 ) ]
premium(t)       = P(t) / LT_NAV(t) − 1
V_Anthropic*(t)  = V_Anthropic(q) × [ 1 + ( P(t)/NAV(q) − 1 − other(t) ) / w_Anthropic ]
```

`NAV(q)` is the last NAV published by day t (as of date q), `w_lab` the lab's weight, `V_lab(q)` the manager's mark at q (last funding round, SpaceX+xAI combined after Feb 2026, VCX's Anthropic mark backed out of its filings), `V_lab(t)` the perp valuation, and `other(t)` the weighted change in the other labs.

## How to reproduce

Requires Python 3.11+ with pandas, numpy, scipy, statsmodels, matplotlib and requests.

```bash
git clone https://github.com/Nyxius-Labs/private-ai-fund-premia
cd private-ai-fund-premia
make fetch     # network; downloads are cached in data/raw/ (not in the repo)
make all       # offline, about 2 minutes: output/, figures/, figures/portfolio/
```

`data/prices.csv` is not in the repo because the Yahoo endpoint is not licensed for redistribution; `make fetch` rebuilds it. Every other input is in `data/`. On 2026-12-07 the raw caches rebuilt `data/prices.csv`, `data/perps_daily.csv` and `data/holdings_destiny_wayback.csv` byte for byte. Set `MARK_MODE=round` to mark every lab at its last round instead of VCX's filed Anthropic mark.

**SEC note.** `www.sec.gov` refuses automated requests without a contact in the User-Agent. `fetch_sec.py` reads its User-Agent from the first line of `~/.config/sec/ua` (for example `your-project/1.0 you@example.com`) and falls back to `research-pilot/0.1` if the file is missing. The value is never printed. With the fallback, `www.sec.gov/Archives` returns HTTP 403; `data.sec.gov` works.

**Hand-collected inputs.** `data/nav_obs.csv` (18 NAVs with publication dates: quarter ends, a tender NAV, IPO NAVs), `data/holdings.csv` (VCX and RVI weights from N-CSR and semi-annual reports) and `data/private_rounds.csv` (funding rounds, tenders, IPO prices) were compiled by hand with a source URL on every row. They are inputs, not script outputs.

## Data sources

| Data | Source | Count |
|---|---|---|
| Daily prices (funds, SPCX, ANT, QQQ, SPY, placebo funds) | Yahoo chart endpoint (unofficial) | ~15,300 rows |
| Private-company perps (`vntl:*`, `io:ANTH`, `io:OAI`) | Hyperliquid info API, HIP-3 | 213 / 206 / 265 perp-days (Anthropic / OpenAI / SpaceX) |
| NAVs with publication dates | SEC XBRL company facts and filings, fund reports | 18 observations |
| DXYZ holdings | Wayback Machine captures of the fund's holdings page | 59 captures downloaded, 27 with the table |
| VCX, RVI holdings | N-CSR and semi-annual reports | by quarter |
| UK trust daily NAVs (companion pilot) | investegate.co.uk RNS announcements | 5,158 trust-days |

## Folder map

```
├── writeup.md                 the article (paper/writeup.tex and .pdf are built from it: make paper)
├── x_thread.md                X thread
├── code/
│   ├── fetch_*.py, parse_wayback.py   scrapers (network)
│   ├── analysis.py                    look-through NAV, implied value, event studies
│   ├── make_portfolio_figures.py      the four article charts
│   └── blog_figures.py                SVG charts for the nyxius.io post
├── data/                      inputs (hand-collected files carry a source URL per row)
│   └── uk_trusts_spacex.csv   UK trust NAV and price series for figure 4
├── output/                    results.md and CSVs written by analysis.py
├── figures/                   working charts; figures/portfolio/ holds the article charts
└── docs/                      the original pilot memo and scoop-check scripts
```

## Limits

- Four US funds with quarterly NAVs; one listing (SpaceX) that moved the UK trusts. DXYZ's sample starts mid-2025 though it listed in 2024.
- Holdings weights are quarterly; two VCX Q2 weights are interpolated.
- No Anthropic perp traded from 15 June to 19 August 2026, and no OpenAI perp until 2 September; the last perp price is carried across the gap.
- Share issuance (DXYZ's $1bn at-the-market sale from 26 May, VCX's in September) overlaps the fall in premiums.
- Tests of whether fund returns track their holdings are too noisy to read (DXYZ weekly beta 1.18, SE 1.36; RVI daily 6.1, SE 1.8; VCX weekly on Anthropic −1.2, SE 0.3).
- The Yahoo endpoint is unofficial and not licensed for redistribution; do not republish `data/prices.csv`.

## License

Code: MIT (see `LICENSE`). Text and figures: CC BY 4.0. Third-party data keep their own terms.
