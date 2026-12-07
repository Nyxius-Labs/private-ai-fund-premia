# Claims ledger: "What VCX's price said about Anthropic"

Audit started 2026-12-07 on branch `rigor-audit` from main @ 2382560.
Texts covered: `writeup.md`, `x_thread.md`, `README.md`, and the published post `~/ext/nyxius-labs/blog/vcx-anthropic/index.html` (read only).
Pipeline: `PYTHONPATH=~/economics/pilots/.pylib make all` (offline from `data/`); `make fetch` refetches.
Artifacts: `output/results.md` (written by `code/analysis.py`), `output/*.csv`, figure scripts print the labelled numbers.
UK trust numbers come from the companion pilot `~/economics/pilots/trust_ipo_reveal` via `data/uk_trusts_spacex.csv`.

## A. Numerical claims

| # | Claim (where) | Artifact |
|---|---|---|
| C1 | VCX closed $380 on 2026-03-25; "last reported NAV" $18.97; price 20x NAV (writeup l.3, blog, thread 1/5, README) | prices.csv; nav_obs.csv; results.md "Premium levels" |
| C2 | About a fifth of VCX was Anthropic; Anthropic 16%-22% of VCX (writeup, blog) | holdings.csv |
| C3 | VCX-implied Anthropic value $44.1T on 2026-03-25; perp $0.6T; last round $380bn (all texts) | results.md; output/vcx_implied_anthropic.csv |
| C4 | Implied value 10-40x the perp "for most of spring 2026"; lines crossed by November (writeup) | vcx_implied_anthropic.csv |
| C5 | Peak premiums: VCX +1,903% first week; DXYZ +484% July 2025 ("about six times"); RVI ~3x (+206%) May 2026 (writeup, blog fig 1 caption) | results.md; fig2 print |
| C6 | 3 Dec 2026: VCX -30%, DXYZ -32%, RVI -34%, RVII -42% vs NAV (all texts) | results.md "Latest day" |
| C7 | ~15,300 price rows; 213/206/265 perp-days; 14 NAV obs; 64 Wayback captures, 6 quarters (writeup, blog, README) | prices.csv, perps_daily.csv, nav_obs.csv, raw/wayback |
| C8 | Ventuals shut 15 Jun 2026; io:ANTH from 19 Aug, io:OAI from 2 Sep (writeup, blog) | perps_daily.csv; data/perp_specs.md |
| C9 | SpaceX post-IPO value = SPCX close x 13.08bn shares (writeup) | spacex_ipo.md |
| C10 | Median implied $14.7T vs perp $1.09T over 59 pre-SpaceX-IPO days (all texts) | results.md |
| C11 | Monthly median implied/perp 34.7 (Mar), 1.15 (Sep), 0.25 (Nov) (writeup, blog) | results.md |
| C12 | Implied value negative on 10 trading days from 19 Nov (writeup, blog) | results.md |
| C13 | Perp look-through NAV moves VCX peak premium from +1,903% to +1,670% (writeup, blog) | results.md |
| C14 | 20-day window around SpaceX first trade 12 Jun: all three funds fell vs QQQ; DXYZ bottom 0.3% of 20-day windows; three non-AI funds 71st-74th percentile (writeup, blog) | output/k4_placebo.csv |
| C15 | VCX peaked 21 May (a day after public S-1), -57.7% by 11 Jun; DXYZ -45.7%, RVI -50.7% from peak; IPO day DXYZ -25.1%, VCX +6.3%, RVI -3.0% (writeup, blog) | results.md K1 |
| C16 | RVI held no SpaceX before IPO (writeup, blog, thread) | holdings.csv |
| C17 | 9 NAV publications: mean NAV change +28%, mean AR[0,1] -4.1%; 10 rounds/tenders: mean implied +11.2%, AR -3.0% (all texts) | output/k3_events.csv |
| C18 | UK: 3 Baillie Gifford trusts held 17%-23% in SpaceX; SMT NAV +15.6% price -1.4%; EWI NAV +19.7% price +7.2%; USA NAV +12.8% price -3.9%; NDX in GBP +4.3%; SMT premium +5.3% to -11.7% discount; predicted 12.4% vs observed 12.7% (writeup, blog, thread) | data/uk_trusts_spacex.csv; ../trust_ipo_reveal |
| C19 | DXYZ weekly beta on holdings 0.99, SE 1.30 (all texts) | output/k2_betas.csv |
| C20 | "More than 70 times what a perp said" at peak (writeup, blog) | 44.1/0.6 |

## B. Factual claims (verify against primary sources)

| # | Claim | Source in repo |
|---|---|---|
| F1 | VCX (Fundrise) listed March 2026 (19 Mar); RVI listed March 2026 (6 Mar); DXYZ listed 2024 | fund_nav_sources.md |
| F2 | SpaceX public S-1 20 May 2026; priced $135 on 11 Jun; first trade 12 Jun 2026; 13.08bn shares | spacex_ipo.md, private_rounds.csv |
| F3 | Anthropic listed 19 Nov 2026 (priced $83 on 18 Nov) | private_rounds.csv |
| F4 | Anthropic last round $380bn (Series G, Feb 2026) as of 25 Mar; Series H $965bn 28 May | private_rounds.csv |
| F5 | DXYZ $1bn ATM began 26 May 2026; VCX ATM from Sep 2026 | fund_nav_sources.md |
| F6 | Before June 2026 a retail investor could not buy Anthropic, OpenAI or SpaceX shares | none |
| F7 | Bloomberg, PitchBook, Morningstar covered the premiums and collapse | fund_nav_sources.md links |
| F8 | VCX NAV 18.97 (3/31), 21.70 (6/30), 22.33 (9/30) and publication dates; DXYZ, RVI, RVII NAVs and dates | nav_obs.csv |
| F9 | Holdings weights per fund/quarter | holdings.csv, holdings_destiny_wayback.csv |
| F10 | SEC archive refused automated requests without contact address (so N-PORT holdings not parsed) | README |

## C. Methods and the assumptions they need

| # | Method | Assumptions |
|---|---|---|
| M1 | Premium to "reported NAV" (prem_reported) | The NAV used was public on the price date (no look-ahead); NAV per share consistent with share count |
| M2 | Look-through NAV: NAV(q) x [1 + sum w (V(t)/V(q) - 1)] | Manager marked each lab at the last round at quarter end (V(q)); weights correct at q; perp quotes the same equity claim (fully diluted valuation, no pref/SPV discount); non-lab holdings flat |
| M3 | Implied Anthropic value | Same as M2; whole premium attributed to Anthropic; NAV(q) used must exist/be known; sensitivity to w, V(q) |
| M4 | K1 IPO windows; K4 placebo percentile ranks | Overlapping windows; non-independent placebos; one event; survivorship in fund choice |
| M5 | K3 event study around NAV publications and rounds | Event dates are first public dates; news was not already priced; QQQ as benchmark; no inference reported (n=9, n=10) |
| M6 | K2 regressions of fund returns on holdings-weighted perp returns | Perp gaps handled; HAC; small n |
| M7 | UK trusts NAV vs price, predicted NAV gain = weight x SpaceX move from $135 | Trust's pre-IPO SpaceX mark equals $135 per share; weights correct; daily NAV dates |
