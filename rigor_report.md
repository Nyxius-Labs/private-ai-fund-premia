# Rigor report: "What VCX's price said about Anthropic"

Audit date: 2026-12-07. Branch `rigor-audit` (local, not pushed), from `main` @ 2382560.
Process: claims ledger (`claims_ledger.md`), then five independent auditors (Reproducer, Methods Validator, Skeptic A, Skeptic B, Claims and Citations), then fixes, then a re-audit. One line per round is in `rigor_log.md`.

## Verdict

**PASS** after three rounds (final round: all five auditors on 2ef8f4c plus last wording fixes). No FATAL or MAJOR finding is open. Every method is VALID WITH CONDITIONS, and the writeup states each condition.

The previous version was **wrong** on several points: the "last reported NAV", the look-ahead NAVs behind every series, the UK finding, "prices ignored NAV updates in every fund", and DXYZ's "in its history" rank. See the table below. The headline order of magnitude survives: $45.7T on 25 Mar, 44-76x the perp across inputs, about 16x at the 59-day median. The second headline ("prices ignored NAV updates") does not survive. The US evidence cannot be told apart from ordinary days, and the UK trusts point the other way.

Remaining MINOR items:
- K4 has no block or non-overlapping p-value; the text states the overlap caveat.
- The K3 IPO-event skip keys on the source text.
- DXYZ's 12/31/25 Anthropic weight of 0 is medium confidence.
- The external Financial Samurai figure is cited from https://www.financialsamurai.com/how-to-invest-in-anthropic-before-the-ipo/ (20 Nov 2026: about $623bn implied by VCX at $14.30).

## What changed from the original, and why

| # | Original claim | Problem found | Now |
|---|---|---|---|
| 1 | "Its last reported NAV was $18.97" on 25 Mar; VCX 20x NAV, peak premium +1,903% | $18.97 is the 31 Mar NAV, published 1 Jun (N-PORT, N-CSR). The code fell back to the first NAV in the file whenever no NAV was yet public. The public NAV on 25 Mar was $18.26, as of 2 Mar (SC TO-I/A, filed 9 Mar 2026). The same look-ahead hit 50 VCX days, 45 DXYZ days and 63 RVI days. | Every series uses only NAVs published by that day. VCX is at 20.8x and +1,981% on 25 Mar. |
| 2 | Implied Anthropic value $44.1T on 25 Mar; ">70 times" the perp | Same look-ahead, plus SpaceX marked at $1,000bn although the weights, the perp and the share count refer to SpaceX+xAI ($1,250bn) | $45.7T, 76x the perp. Across the input changes tested (weight, marketability discount, a Q1 mark at the Q2 mark-to-round ratio, a joint worst case, the ex-post NAV) it is $26.3T to $45.7T, 44x to 76x. The 59-day pre-IPO median is about 16x. |
| 3 | Pre-IPO median $14.7T vs perp $1.09T; monthly ratio 34.7 / 1.15 / 0.25; lines "crossed by November" | Look-ahead. The fund was assumed to mark Anthropic at the $965bn Series H, but VCX's filings show the stake marked at about $590bn. | Median $14.9T vs $1.09T. Monthly ratio 35.8 (Mar), 0.70 (Sep), 0.20 (Nov). Below the perp from 9 Sep. With round marks the Sep ratio is 1.15; with a $433bn mark it is 0.51. |
| 4 | "Ten to forty times the perp for most of spring" | Only 64% of days fall in that range | "Between 7 and 76 times, above 10 on two days in three" |
| 5 | "About a fifth" of VCX was Anthropic | The 25 Mar weight is 16.5% | "About a sixth (16.5%)" |
| 6 | DXYZ "peaked at +484% in July 2025" | Look-ahead NAV, and the sample starts mid-2025 although DXYZ listed in March 2024, when it traded near $100 against a NAV under $5 | +541% within the sample from mid-2025, with the 2024 premium stated |
| 7 | DXYZ's 20-day IPO-window fall is in the "bottom 0.3% of all 20-day windows in its history" | The placebo set started June 2025. Windows overlap. The result rests on the single −25.1% IPO day. | 0.3% since June 2025, 4.1% since listing, with the overlap and single-day caveats |
| 8 | "VCX peaked on 21 May"; "most of the fall came before the listing"; thread: "The SpaceX IPO did not cause it" | 21 May was a spring high (the peak was 25 Mar). "Most" holds only in premium points (60-63%). In log terms 29-45% came before. | Both measures reported. Thread says the listings cannot be shown to have caused it. |
| 9 | "Prices ignored NAV updates", "in every fund", "at no point did their prices respond" | No inference. Much of the NAV news was public already (rounds). The round dates were not first reports, and with first-report dates the round mean flips from −3.0% to +4.1%. The result is fragile to the window. Fund by fund it is n = 3 to 6. | 11 NAV publications (VCX's and DXYZ's first added after the NAV fix; RVI's IPO-anchored one dropped as a fee drag): NAV +24.2%, price −5.1% (95% CI −9.1% to −1.1%, events treated as independent). Random-day draws are lower 11% of the time. On the news part of NAV (+13.7%) the slope is 0.19 (HC3 95% CI −0.03 to +0.42; fund fixed effects 0.13, SE 0.09). Stated as not distinguishable from ordinary days. Round events are reported as uninformative (4 of 5 priced below the prior-day perp). |
| 10 | UK trusts: "the market did not pay for the re-marks"; SMT NAV +15.6% vs price −1.4% from 20 May | The window starts at the peak premium. From 3 Mar to 20 May, SMT's price rose 22.6% against NAV +8.8% (log premium from −8.6% to +5.3%; 2025 mean −10.8%, sd 1.7). From 3 Mar to 10 Jul, price +23.2% vs NAV +19.9%. USA is similar. EWI's price lagged by 7 points. The "predicted 12.4% vs observed 12.7%" check only confirms that the mark reached $135 in the listing week; Baillie Gifford had carried SpaceX lower before. | Reframed. UK prices rose before the managers re-marked SpaceX. Priced against the post-re-mark NAV (15 Jun), SMT's 20 May price was at a −10.3% log premium, about its 2025 average. This is the opposite of "prices ignored NAV". The start-date dependence is stated, and the predicted-vs-observed check is dropped. |
| 11 | "Before June 2026 a retail investor could not buy shares in Anthropic, OpenAI or SpaceX" | Anthropic listed in November, OpenAI is still private, and other retail routes existed (XOVR, ARK Venture, UK trusts) | Corrected |
| 12 | K2: only DXYZ's beta (0.99, SE 1.30) quoted | Selective. RVI daily 6.06 (SE 1.85) and VCX weekly Anthropic −1.19 (SE 0.33) were not mentioned. | All reported, with a multiplicity caveat. After the SpaceX merger-unit fix DXYZ weekly is 1.18 (SE 1.36). |
| 13 | "64 Wayback captures, 6 quarters"; "14 NAV observations" | 64 listed, 59 downloaded, 27 with the table. NAVs are now 18 with three IPO/tender rows. | Corrected |
| 14 | Novelty | Financial Samurai (20 Nov 2026) already backed an implied Anthropic value out of VCX's price. The method is the Lamont-Thaler (2003) stub value. | Cited; novelty narrowed |
| 15 | RVII 30 Jun NAV published 13 Aug | First filed in the 10-Q of 28 Sep | Fixed; RVII IPO NAV added (offer price, flagged) |
| 17 | SpaceX values across the xAI merger | Pre-merger rounds and perp were in standalone units, post-merger in combined units | Pre-merger values scaled by 1.25 so that ratios across the merger equal a SpaceX holder's return |
| 18 | RVI peak +206% (look-ahead) | Real-time NAV: the IPO NAV of about $24.15 ($658M ex fees / 27.25M shares) | +205% |
| 19 | Anthropic IPO window | Already computed but not reported; VCX −30% vs DXYZ +1.4% relative to QQQ (simple returns) despite similar Anthropic weights | Reported, as more evidence that moves do not line up with exposure |
| 20 | RVII as a comparison | Listed in August 2026, so it cannot be a control for the collapse | Stated |
| 16 | Perp gap | During the June-August gap the look-through fell back to the last round, which made the series jump | Last perp value carried forward |

## Reproduction table (round 1, Reproducer)

| Item | Status |
|---|---|
| prices.csv, perps_daily.csv, perps_funding.csv, holdings_destiny_wayback.csv rebuilt from raw caches | REPRODUCED (byte-identical) |
| Live spot checks (VCX 25 Mar close 380; DXYZ 10 Jul 2025 close 40.42; SPCX closes; vntl:ANTHROPIC 25 Mar 600.0) | REPRODUCED |
| Original C1-C20 from the original code | REPRODUCED except C7 (Wayback counts) and C14 ("in its history"); C1/C5 labels wrong (look-ahead) |
| UK numbers (trust_ipo_reveal) | REPRODUCED |
| Revised numbers (rounds 2 and 3) | REPRODUCED: all output files byte-identical on rerun from archive; every number in writeup.md, README.md and x_thread.md traced to output/ |
| VCX $18.26 tender NAV | REPRODUCED by the lead from the SC TO-I/A text (generic User-Agent) |
| DXYZ $6.31 Q1 2025 NAV | VERIFIED via Business Wire release of 13 Jun 2025 (claims auditor); not in XBRL |

## Methods table

| Method | Round 1 | After fixes |
|---|---|---|
| M1 premium to reported NAV | INVALID as worded (look-ahead) | VALID WITH CONDITIONS (stated in writeup) |
| M2 look-through NAV | VALID WITH CONDITIONS (marks, SpaceX base failing) | VALID WITH CONDITIONS (stated in writeup) |
| M3 implied Anthropic value | VALID WITH CONDITIONS | VALID WITH CONDITIONS (stated in writeup) |
| M4 K1/K4 IPO windows | VALID WITH CONDITIONS | VALID WITH CONDITIONS (stated in writeup) |
| M5 K3 event study | INVALID as framed | VALID WITH CONDITIONS (stated in writeup) |
| M6 K2 betas | VALID WITH CONDITIONS | VALID WITH CONDITIONS (stated in writeup) |
| M7 UK trusts | VALID WITH CONDITIONS ($135 base) | VALID WITH CONDITIONS (stated in writeup) |

## Not audited / open

- The values of RVI's NAVs (24.05, 25.02, 29.20) and DXYZ's 6.92, 11.37 and 38.32 were not re-read from primary filings in this audit. They are not in XBRL. SEC Archives needs a contact User-Agent, which was not sent.
- VCX's 8-K of 2026-07-27 was not read.
- VCX's Q1 Anthropic weight (16.5%) and its Q3 weights come from a secondary source (CrowdfundedWealth summary of the N-CSR/N-CSRS).
- The VCX Anthropic mark of $590bn assumes no Anthropic was bought in Q2. The $433bn and round-mark variants are reported.
- Perp settlement and print quality: the 25 Mar perp close of 600.0 was a thin print at the day's high.

## Published blog (nyxius.io/blog/vcx-anthropic/): sentences now wrong, with replacements

The blog was not edited, as the brief requires. Its three inline SVGs must be regenerated from `figures/blog/*.svg` (rebuilt by `code/blog_figures.py`; fig3 now starts on 3 March).

| # | Blog text (abridged) | Replacement |
|---|---|---|
| B1 | Lede: "traded at 20 times … $44.1 trillion … and in every fund we looked at, share prices ignored the managers' own updates" | "At its peak in March 2026, the listed fund VCX traded at 21 times its last published NAV. Backed out through its holdings, its price implied an Anthropic worth $45.7 trillion, when a perpetual future on Anthropic's valuation said $0.6 trillion; over the 59 days before SpaceX listed, the median gap was about 16 times." |
| B2 | "Before June 2026 a retail investor could not buy shares in Anthropic, OpenAI or SpaceX directly. They could buy a few listed closed-end funds…" | "Until SpaceX listed in June 2026 and Anthropic in November, US retail investors could not buy their shares directly, and OpenAI is still private. Exposure came through an ETF with a SpaceX sleeve (XOVR), an interval fund (ARK Venture), UK investment trusts and a few listed closed-end funds: VCX (Fundrise), DXYZ (Destiny Tech100) and RVI (Robinhood Ventures)." |
| B3 | "…against a last reported NAV of $18.97." | "On 25 March 2026 VCX closed at $380 a share, against a last published NAV of $18.26, as of 2 March." |
| B4 | Fig 1 caption: "last reported NAV … VCX peaked at 20 times … DXYZ at about six times in July 2025" | "Share price divided by the last NAV published by that day, on a log scale. VCX peaked at 21 times NAV in its first week of trading, DXYZ at 6.4 times in July 2025 (the high of a sample that starts in mid-2025) and RVI at about three times in May 2026. On 3 December 2026 all three traded 30% to 34% below NAV." |
| B5 | "We collected 14 quarterly NAVs … 64 archived copies of DXYZ's holdings page." | "We collected 18 NAVs, each with the date it became public, from SEC filings and fund reports, and the funds' portfolio weights from their reports and from the 27 archived copies of DXYZ's holdings page that contain its exposure table." |
| B6 | "$44.1 trillion … median implied value was $14.7 trillion" | "On 25 March VCX's price implied an Anthropic worth $45.7 trillion, when the perp traded at $0.6 trillion and the last funding round had valued Anthropic at $380 billion. Over the 59 trading days before the SpaceX listing the median implied value was $14.9 trillion against a perp median of $1.09 trillion." |
| B7 | "fell from 34.7 in March to 1.15 in September and 0.25 in November" | "The ratio of the two fell from 35.8 in March to 0.70 in September and 0.20 in November; those late figures depend on VCX's Anthropic mark (1.15 in September at the $965 billion round)." |
| B8 | "A 20% weight … $44 trillion … far too large to come from these choices … +1,903% to +1,670%" | "A 16.5% weight, a quarterly NAV and a thin perp make the implied value fragile, which is why we read $45.7 trillion as a measure of how far the price had moved from the holdings. Changing the weight, the mark and the NAV gives $26 to $46 trillion, or 44 to 76 times the perp, and marking the labs to the perps lowers VCX's peak premium only from +1,981% to +1,613%." |
| B9 | "DXYZ's fall ranks in the bottom 0.3% of all 20-day windows in its history" | "…all three funds fell against the Nasdaq-100. DXYZ's fall ranks in the bottom 0.3% of 20-day windows since June 2025 and the bottom 4.1% since its 2024 listing, driven by a 25.1% fall on the IPO day. Three funds with no AI holdings ranked between the 71st and 74th percentile." |
| B10 | "But most of the fall came before the listing, since VCX peaked on 21 May and had lost 57.7% by 11 June, and RVI held no SpaceX and fell anyway." | "Measured from each fund's spring high, about 60% of the drop in premium points came before 11 June, but less than half in log price-to-NAV terms. RVI held no SpaceX and fell anyway, and at the Anthropic listing VCX fell 30% against QQQ while DXYZ, with the same 21% weight, rose 1.4%. With three funds we cannot separate a loss of access value from the end of a broad retail run." |
| B11 | Heading "Prices ignored NAV updates"; "The pattern that holds in every fund concerns updates to NAV." | Heading "What prices did when NAVs were updated"; sentence "We also checked what prices did when NAVs were updated." |
| B12 | "Across nine NAV publications … NAV rose 28% … price fell 4.1% … ten funding rounds … 11.2% … 3.0%." | "Across 11 NAV publications by the US funds, NAV rose 24.2% on average and the price fell 5.1% against the Nasdaq-100 over that day and the next, but random days of the same funds gave a lower mean 11% of the time, and the response to the part of NAV that was news is not pinned down (slope 0.19, 95% interval −0.03 to +0.42). Four of the five funding rounds with a traded perp priced below the perp the day before." |
| B13 | Whole UK paragraph (incl. "NAV rose 15.6% while its share price fell 1.4%", "12.4% … 12.7%", "US Growth shows the same gap") | "London-listed trusts that publish a daily NAV tell a different story. Three Baillie Gifford trusts held 17% to 23% of their portfolios in SpaceX at the listing. Scottish Mortgage's share price rose 22.6% from 3 March to SpaceX's S-1 on 20 May while its NAV rose 8.8%; its NAV then caught up in steps on 3, 12 and 15 June as SpaceX was re-marked, while the price slipped 1.4%. Priced against the re-marked NAV, its 20 May share sat at a 10.3% discount, close to its 2025 average of 10.8%. Baillie Gifford US Growth looks the same; Edinburgh Worldwide does not, and starting the window in mid-April weakens the pattern." |
| B14 | Fig 3 caption: "About 22% of the trust was in SpaceX." (MINOR) | "Scottish Mortgage's daily NAV and share price, log change since 3 March 2026. SpaceX was 22% of the trust on 11 June (Baillie Gifford). NAVs are from the trust's daily stock exchange announcements." |
| B15 | Limitations: "four funds with 14 quarterly NAVs … weekly beta for DXYZ of 0.99 and a standard error of 1.30" | "The US evidence comes from four funds with 18 NAVs, and only one listing, SpaceX, was large enough to move the UK trusts. Tests of whether the funds' returns track their holdings' returns are too noisy to read, with a weekly beta for DXYZ of 1.18 and a standard error of 1.36." |
| B16 | Implications: "more than 70 times … mostly before the listings, and at no point did their prices respond to the NAV updates … the reported NAV was not what the market was trading." | "At its peak, VCX's price could only be justified by an Anthropic worth about 76 times what the perp said (44 to 76 across the inputs we tested, about 16 at the 59-day median). The funds then fell to ordinary discounts, part before the listings and part after. When the US funds published new NAVs their prices did not rise on average, but there are too few events to say more, and in London two of three trusts' prices moved ahead of the managers' re-marks." Delete the final sentence. |

A short correction note at the top of the post is advisable, since the headline number, the UK finding and the "every fund" claim changed.
