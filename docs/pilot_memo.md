# Pilot: what do public markets pay for private AI?

**Verdict (2026-12-04): REDESIGN. Publishability: weak as designed (possible after the redesign below).** Three listed funds that hold stakes in Anthropic, OpenAI and SpaceX (VCX, DXYZ, RVI) traded far above their net asset value in spring 2026 and now trade 30 to 34% below it. At its highest close (25 March 2026), VCX traded at 20 times its reported NAV. Backing the price out through its holdings, VCX's price implied that Anthropic was worth $44.1T on that day, when the Hyperliquid perp said $0.6T. Before the SpaceX IPO the median implied value was $14.7T, against a perp median of $1.09T. The first stage is visible by eye. All three funds fell sharply relative to QQQ in the 20 trading days around SpaceX's first trade, and placebo funds did not. But the fall does not scale with SpaceX holdings: RVI held no SpaceX and fell too. Most of the fall came in the four weeks before the listing, not on the day. Fund returns do not track the value of their holdings (K2), with standard errors too wide to say more. Prices do not react when funds publish re-marked NAVs (K3). The funds share a common component in their returns, which the fund holding no AI labs (RVII) does not share. What the data carry is one retail mania and its end, in four funds with quarterly NAVs. The financial press has already covered that story. A paper needs many more vehicles and listing events.

## What was run
One command: `PYTHONPATH=../.pylib python3 analysis.py`. Its inputs are fetched once by `fetch_prices.py`, `fetch_perps.py`, `fetch_sec.py` (see the SEC note below), `fetch_wayback.py` + `parse_wayback.py`, and `scoop_check.py` / `scoop_abstracts.py`.

**Prices.** Daily closes from Yahoo's public chart endpoint (pattern from `../ai_launch_saas_stocks/fetch_prices.py`) for:
- the funds: VCX, DXYZ, RVI, RVII and XOVR, plus 9984.T (SoftBank; downloaded, not used);
- the listed labs: SPCX (SpaceX, first trade 2026-06-12) and ANT (Anthropic, first trade 2026-11-19);
- controls: SPY, QQQ, IGV, ARKK, and three funds outside AI as placebos (BIZD, a BDC ETF, and PDI and NUV, two closed-end funds).

**Perps.** Hyperliquid HIP-3 daily candles and hourly funding (`data/perps_daily.csv`, `data/perps_funding.csv`; funding was saved but not used). I used the following series to map each lab to a dollar value in $bn (`data/perp_specs.md`):
- Ventuals `vntl:ANTHROPIC`, `vntl:OPENAI` and `vntl:SPACEX`, quoted as valuation / 1e9. They run from Nov 2025 until the protocol shut down on 2026-06-15; SPACEX settled at the IPO.
- EntropyIO `io:ANTH` (from 2026-08-19) and `io:OAI` (from 2026-09-02), also quoted in $bn.
- For SpaceX after listing, SPCX × 13.08bn shares.

`xyz:ANT`, `para:ANTH` and `xyz:SPCX` are quoted per share. I fetched them but did not use them for valuations. For Anthropic and OpenAI there is no perp from 2026-06-15 to 2026-08-19.

**NAV.** No fund publishes a daily NAV. All four publish a quarterly NAV, 6 to 60 days after quarter end (`data/nav_obs.csv`, 14 observations, each with its source and publication date). The sources are:
- SEC XBRL company facts (data.sec.gov);
- fund reports and press releases, collected by a research agent with a URL on every row.

For the premium I use the last *published* NAV. The look-through NAV starts from the quarter-end NAV.

**Holdings.** Weights in Anthropic, OpenAI and SpaceX by fund and quarter (`data/holdings.csv`). The sources are:
- DXYZ: 6 quarters, parsed from 64 Wayback captures of destiny.xyz/tech100 (`data/holdings_destiny_wayback.csv`);
- VCX and RVI: N-CSR and semi-annual reports.

Two VCX Q2 weights are interpolated and labelled as such.

**SEC note.** `www.sec.gov/Archives` returned HTTP 403 ("Undeclared Automated Tool") to the User-Agent `research-pilot/0.1`. `data.sec.gov` and `efts.sec.gov` returned 200. So N-PORT XML holdings were **not parsed**. SEC wants a User-Agent that includes a contact email; whether to add one is the user's call.

**Rounds.** Rounds, tenders and IPO prices for Anthropic, OpenAI, SpaceX, xAI and Databricks, 2025–2026, with source URLs (`data/private_rounds.csv`; IPO details in `data/spacex_ipo.md`). SpaceX priced at $135 on 2026-06-11 ($1.77T) and closed its first day at $160.95.

**Look-through NAV (the model).** For each fund-day:
- LT NAV = quarter-end NAV × [1 + Σ_lab weight × (V_lab,t / V_lab,quarter-end − 1)].
- V_lab,quarter-end is the last round at quarter end, which assumes the fund marked each lab at its last round.
- V_lab,t is either the last round (version i) or the perp-implied value (version ii).
- The adjusted premium is price / LT NAV − 1.
- The implied Anthropic value solves price = LT NAV for VCX, with OpenAI and SpaceX at their perp values.

SoftBank's sum-of-the-parts stub was skipped for time.

## What it found (`output/results.md`)
1. **Levels (`figures/fig1_premia.png`).**
   - Highest closing premium on reported NAV: VCX +1,903% (25 Mar 2026; +1,670% on the perp look-through NAV), RVI +207% (13 May), DXYZ +484% (10 Jul 2025; the sample starts at its first available NAV, June 2025).
   - On 3 Dec 2026 every fund trades below NAV:

     | Fund | On reported NAV | On perp look-through NAV |
     |---|---|---|
     | VCX | −30% | −47% |
     | DXYZ | −32% | −49% |
     | RVI | −34% | −37% |
     | RVII (holds no AI lab) | −42% | (same) |

   - The VCX-implied Anthropic value peaked at $44.1T on 25 Mar (perp $600bn). Its monthly median ratio to the perp falls from 34.7 (March) to 1.15 (September) and 0.25 (November).
   - Since 19 Nov (the Anthropic IPO) the implied value is below zero: VCX trades below the value of its other holdings (`figures/fig4_implied_anthropic.png`).
2. **K1, SpaceX IPO (`output/k1_ipo_windows.csv`, `figures/fig2_ipo_windows.png`).**
   - Relative log return against QQQ from day −1 to day +19:

     | Fund | SpaceX weight | Relative log return | Mean premium, 20 days before | Mean premium, 20 days after |
     |---|---|---|---|---|
     | VCX | 4.0% | −0.60 | +963% | +349% |
     | DXYZ | 14.5% | −0.36 | +96% | +8% |
     | RVI | 0% | −0.17 | +100% | +46% |

   - XOVR, an ETF that holds SpaceX, moved +0.01.
   - **The size of the fall does not line up with SpaceX weight:** VCX fell most with 4%, and RVI fell with none. There are only three funds.
   - **Timing:** most of the decline came before the listing. VCX peaked on 21 May, a day after the public S-1, and was −58% by 11 June; DXYZ was −46% from its 11 May peak, and RVI −51%. On the first trading day DXYZ fell 25%, VCX rose 6% and RVI fell 3%. DXYZ also launched a $1bn at-the-market share sale on 26 May, inside the pre-window.
3. **K1, Anthropic IPO (k = 10).**
   - VCX, which holds about 21% Anthropic, fell 0.35 log points relative to QQQ, including about 35% over the first two trading days (fig. 2).
   - DXYZ, which holds a similar 21%, moved +0.01, and RVI moved −0.05.
   - Against its own volatile history, VCX's move is z = −0.58. One fund falls and the other does not, so this is not a pattern.
4. **K2, do prices track holdings? (`output/k2_betas.csv`, `figures/fig3_k2_betas.png`).** This is the beta of fund returns on the holdings-weighted perp return. A value of 1 means the price follows the holdings.
   - DXYZ: 0.22 daily (SE 0.41, n = 202) and 0.99 weekly (SE 1.30, n = 42).
   - VCX: −0.51 daily (SE 1.07) and −2.62 weekly (SE 2.13).
   - RVI: 6.06 daily (SE 1.85), where h is only an 11% OpenAI position.
   - Lab by lab (weekly), VCX loads −1.19 (SE 0.33) on the Anthropic perp. That is a weight of 0.19 with the wrong sign: VCX's premium deflated while the Anthropic perp rose.
   - **Common factor.** After removing h and QQQ, weekly residuals correlate 0.65 (VCX–DXYZ), 0.62 (VCX–RVI) and 0.43 (DXYZ–RVI), over 25 to 27 weeks. VCX on DXYZ residuals gives 0.92 (t = 3.7). RVII, which holds no AI lab, correlates −0.02 to 0.27 with the others (13 weeks).
5. **K3, re-mark news (`output/k3_events.csv`).**
   - NAV publications (9 events): the mean published NAV change is +28%, and the mean abnormal return over [0,+1] is −4.1%. Prices do not jump when a higher NAV comes out.
   - Round and tender dates (10 events): the mean implied NAV move is +11.2%, and the mean abnormal return is −3.0%.
   - The one large move came before the news. DXYZ rose 38.6% relative to QQQ in the five days before the 13 Dec 2025 SpaceX tender (press reported it on 5 Dec), then fell 23.2% on [0,+1].
   - The funds say NAV re-marks happen only at quarter end, and VCX left its Anthropic mark unchanged from June to September (`data/fund_nav_sources.md`).
6. **K4, placebos (`output/k4_placebo.csv`).** Each fund's 20-day relative return at the SpaceX IPO is ranked against the same statistic on every other date in its sample:

   | Fund | Percentile rank at the IPO |
   |---|---|
   | DXYZ | 0.3% |
   | RVI | 3.9% |
   | VCX | 7.5% (its placebo sd is 0.47) |
   | XOVR | 75% |
   | BIZD | 71% |
   | PDI | 74% |
   | NUV | 73% |
   | ARKK | 80% |

   The non-AI funds and the SpaceX ETF did not move. At the Anthropic IPO, no fund falls below its 25th percentile, apart from VCX (26th).

## Power (`output/power.csv`)
- **Usable data:** 361 DXYZ fund-days (from July 2025), 189 RVI, 180 VCX and 79 RVII; 213 Anthropic, 206 OpenAI and 265 SpaceX perp-days; 14 NAV observations; 19 K3 events; 22 to 42 weekly K2 observations per fund.
- **K2:** the MDE for beta is 1.16 (DXYZ, daily) to 5.95 (VCX, weekly). I assume a prior of 0.5 for the excess of beta over 1: a premium that moves one-for-one with holdings' value would give an excess of 1, and I halve it. At that prior, power is 0.06 to 0.23, Type S is up to 0.25, and Type M is 2.1 to 10.
  - **Retrodesign:** a significant K2 beta from this sample would overstate the true effect two to ten times.
- **K1, holdings channel:** the prior is that half the pre-IPO premium times the SpaceX weight disappears, which is 0.018 (VCX) and 0.036 (DXYZ) in log price. The MDE is 1.33 and 0.56, and power is 0.05.
  - The large falls we see are not the holdings channel; the design cannot detect that channel. The broad fall itself is far above the MDE for DXYZ and RVI.

## Scoop check (live, 2026-12-04)
I ran 10 queries through Crossref with the SSRN prefix 10.2139, all of Crossref, and arXiv, for 2025 onward (`scoop_check.py`, raw output in `output/scoop_raw.txt`), and read the closest abstracts (`output/scoop_abstracts.txt`). The queries covered:
- closed-end fund premiums and private companies;
- Fundrise VCX, Destiny Tech100 and Robinhood Ventures by name;
- pre-IPO perpetual futures;
- the SpaceX IPO and closed-end funds;
- retail demand for private AI, retail access, and look-through NAV.

The closest papers:
- **Ewens and Faber (2026), "Liquid Claims on Illiquid Assets"** (SSRN 6524419 / OSF 5897u_v1). It studies 110 interval and tender-offer funds, 2015–2024: a performance gap of about 130 bp per quarter, stale NAVs, and repurchase demand. It covers *unlisted* periodic-liquidity funds and does not study listed premia, AI labs or IPOs. **No overlap** with this design, but it is the natural citation for stale NAVs.
- **Gupta and Polson (2026), "Perpetual Futures for Stocks: The SpaceX Pre-IPO Market"** (SSRN 6972818; Entropy 28(9)). The SpaceX perp forecast the clearing price better than the bookbuilt offer. It uses the same perps but asks a different question.
- **Yang (2026), "The 425× Premium and the 85:1 Discount"** (SSRN 6621378). It covers Chinese AI equity, private versus public valuations; it does not cover funds.
- **Peterson (2026), "Active Flow Management of Closed-end Funds"** (SSRN 7442133). It finds closed-end funds issue shares when premia are high. That fits DXYZ's and VCX's at-the-market sales.
- No academic paper on VCX, DXYZ or RVI premia, or on what IPOs of their holdings do to them.
- The press has the story: Bloomberg (24 Mar, "1,200% above NAV"), MarketWatch/Morningstar (26 Mar), PitchBook ("Why retail's favorite venture funds are sliding off record premiums", Aug), and Morningstar ("Pre-IPO Funds Slump After SpaceX Debut").

**Result:** there is no academic scoop, but the descriptive headline is taken by the press.

## Publishability
- **(a) Source of variation.** The listing of a fund's holding gives retail a direct substitute for the fund. The timing of that listing is set by the company's IPO calendar, not by the fund.
- **(b) Main threat.** The threat is supply and sentiment that move at the same time as the IPO:
  - DXYZ's $1bn at-the-market sale (26 May) and VCX's (9 Sep);
  - VCX's lockup expiry (about 14 Aug);
  - the Ventuals shutdown (15 Jun);
  - the decline started at the S-1 filing (20 May), not at the IPO.

  With three funds, weights cannot separate a holdings channel from a general end of the mania. RVI's fall, with no SpaceX, says it was general.
- **(c) Contribution versus the closest work.** Lamont and Thaler (2003) and the closed-end fund literature (Lee, Shleifer and Thaler 1991) study mispricing against observable NAVs. Here the NAV is quarterly and self-marked, and the perps supply a daily outside price for the private holdings. That measurement, which is a look-through NAV marked to perps, is new. GBTC papers have daily NAVs and a single asset.
- **(d) Power.** K2 and K3 are underpowered by a wide margin (MDE of 1.2 to 6 on a beta). K1 shows a large, visible fall, but there are only three funds and the dose-response fails.
- **(e) Venues.** Review of Asset Pricing Studies, JFQA or Management Science after the redesign; JF, JFE and RFS only with a much larger sample of vehicles and listings.
  - **The first objection at a top journal:** "This is one retail bubble in four thinly floated funds with self-reported quarterly NAVs. The 'premium' is mismeasured, the events coincide with share issuance and lockups, and nothing generalizes."

**Rating: weak** as designed, **possible** after the redesign.

## What to change (redesign)
1. **Many vehicles, many listings.** Build a panel of every listed vehicle with material private holdings:
   - DXYZ since 2024, VCX, RVI and RVII, XOVR;
   - UK investment trusts with private stakes (Scottish Mortgage, Baillie Gifford US Growth, Chrysalis, Augmentum, Molten);
   - listed venture BDCs (SuRo, Firsthand), and the SPAC-era vehicles.

   The events are every IPO of a holding (SpaceX, Anthropic, Klarna, Figma, Chime, CoreWeave and others). The treatment is weight × listing. That gives dozens of fund-events, which turns K1 into a dose-response design.
2. **Supply controls.** Collect share counts from 424B/ATM filings and lockup dates. This needs SEC Archives access, which needs a User-Agent with a contact email. Then test for premium falls that are not explained by issuance.
3. **Better NAV.** UK trusts publish daily NAVs, so K2 and K3 become testable on those. For the US funds, use monthly N-PORT net assets.
4. **Keep the perp look-through.** It is the new measurement. Use the per-share perps (`xyz:ANT`, `xyz:SPCX`) to fill the June–August gap.

## Paper sketch
**Aspirational intro.** Retail investors who wanted a piece of Anthropic or SpaceX in 2026 could buy only listed funds that held small stakes in them. We show they paid up to twenty times the funds' asset value. At the peak, VCX's price implied that Anthropic, about a fifth of its portfolio, was worth more than $40 trillion, while a perpetual future on Anthropic's valuation said $0.6 trillion. Using perps to mark private holdings daily, we build a look-through NAV and show that the premium was not a bet on the labs: fund prices did not follow their holdings' value, and they moved together with each other. When the holdings themselves listed, premia collapsed. Across N listed vehicles and M listings, each percentage point of portfolio weight that becomes directly investable cuts the premium by X points. The premium behaves like a price for access, and it vanishes once access arrives.

**Three exhibits that carry the paper:**
1. `fig4_implied_anthropic`: the implied value of the lab against the perp and the rounds.
2. `fig1_premia`: premium on reported NAV against perp look-through NAV, for all vehicles.
3. A dose-response event study: the premium change against the weight that lists, pooled across all listings, with issuance controls. This one does not exist yet.

**Extra data and work:**
- the multi-vehicle panel above;
- SEC Archives access (424B, ATM, N-PORT);
- UK daily NAVs from AIC or trust websites;
- short interest and borrow fees, to show the limits to arbitrage (not free);
- retail flow data, if any is free;
- the SoftBank sum-of-the-parts stub as an extra vehicle.

## Live dashboard / virality
- **Headline:** At its peak, VCX's share price valued Anthropic at $44 trillion.
- **X post (about 260 characters):**
  > In March, retail paid 20x NAV for VCX, a fund with ~20% in Anthropic. Backed out of the price, VCX said Anthropic was worth $44T. The Hyperliquid perp said $0.6T. Today VCX trades 30% below NAV, and below the value of its other holdings.
- **Figure:** `figures/x_image.png` (1600x900).
- **Dashboard:** a daily page with price / reported NAV and price / perp look-through NAV for each listed private-company vehicle, plus the implied lab value. Charts first. It would refresh from Yahoo, Hyperliquid's info API and quarterly NAVs. The Yahoo endpoint is unofficial and not licensed for redistribution, so a public site needs a licensed price feed.
- **What not to claim:** do not say the SpaceX IPO "caused" the collapse. Most of the fall came in the four weeks before it, and a fund with no SpaceX fell too.

## Files
- `fetch_prices.py`, `fetch_perps.py`, `fetch_sec.py`, `fetch_wayback.py`, `parse_wayback.py`, `scoop_check.py`, `scoop_abstracts.py`, `analysis.py`.
- **Data:**
  - `data/prices.csv`, `data/perps_daily.csv`, `data/perps_funding.csv`;
  - `data/nav_obs.csv`, `data/holdings.csv`, `data/holdings_destiny_wayback.csv`, `data/private_rounds.csv`;
  - `data/spacex_ipo.md`, `data/perp_specs.md`, `data/fund_nav_sources.md`;
  - `data/raw/` (Yahoo, Hyperliquid, SEC company facts, Wayback captures).
- **Output:** `output/results.md`, `premium_panel.csv`, `vcx_implied_anthropic.csv`, `k1_ipo_windows.csv`, `k2_betas.csv`, `k2_lab_betas.csv`, `k2_resid_corr.csv`, `k3_events.csv`, `k4_placebo*.csv`, `power.csv`, `scoop_raw.txt`, `scoop_abstracts.txt`.
- **Figures:** `figures/fig1_premia.png`, `fig2_ipo_windows.png`, `fig3_k2_betas.png`, `fig4_implied_anthropic.png`, `x_image.png`.
