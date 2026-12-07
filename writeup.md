# What VCX's price said about Anthropic

> **Corrected 7 December 2026.** An audit of the first version found several errors. The main ones:
> - The NAV I called "last reported" on 25 March ($18.97) was the 31 March NAV, which was not published until 1 June. The NAV that was public that day was $18.26 (as of 2 March). Every series now uses only NAVs that were public on the day. With this fix the headline rises from $44.1 trillion to $45.7 trillion.
> - The UK trusts do not show prices ignoring NAV. At two of the three, share prices rose before the managers re-marked SpaceX: priced against the NAV after the re-mark, Scottish Mortgage's 20 May price sat near its usual discount.
> - The US evidence that "prices ignored NAV updates" is weaker than I said. Prices did not rise on NAV days on average, but neither the mean nor the response to the news part of NAV can be told apart from ordinary days, across 11 events.
> - DXYZ's peak premium (+484% before, +541% on published NAVs) and its "bottom 0.3% of all windows in its history" only hold for the sample from mid-2025. DXYZ listed in 2024; over its full history the rank is 4.1%.
>
> `rigor_report.md` lists every change.

On 25 March 2026, a listed fund called VCX closed at $380 a share. The last net asset value (NAV) it had published was $18.26 a share, as of 2 March. Buyers were paying 21 times the value of what the fund owned. About a sixth of that portfolio (16.5%, from the 31 March holdings the fund filed later) was Anthropic. Suppose you take the price at face value and ask what Anthropic would have to be worth to justify it. The answer is $45.7 trillion. On the same day, a perpetual future on Anthropic's valuation traded at $0.6 trillion.

![VCX-implied Anthropic value against the Hyperliquid perp](figures/portfolio/fig1_headline_implied_anthropic.png)

The blue line is that backed-out value, day by day. The black line is the perp.

- Over spring 2026 the fund's price implied an Anthropic worth between 7 and 76 times the perp, and more than 10 times it on two days in three.
- From 9 September the implied value stayed below the perp.

This post explains how I built that number and what happened when the holdings went public. It also covers what the funds' prices did when managers published new NAVs.

## Three funds, one way in

Until SpaceX listed in June 2026 and Anthropic in November, US retail investors could not buy their shares directly; OpenAI is still private. Exposure came through a few vehicles: an ETF with a SpaceX sleeve (XOVR), an interval fund (ARK Venture), a few UK investment trusts, and listed closed-end funds holding small stakes. This post is about the closed-end funds:

- **VCX** (Fundrise), listed on 19 March 2026;
- **DXYZ** (Destiny Tech100), listed since March 2024;
- **RVI** (Robinhood Ventures), listed on 6 March 2026;
- **RVII**, a second Robinhood fund that holds no AI lab, which I use as a comparison.

A closed-end fund's premium is its share price divided by its NAV, minus one. A premium of zero means the market values the fund at what it owns. The next chart shows the premium for the three funds that hold AI labs. It always uses the last NAV the fund had published by that day.

![Premium to published NAV for VCX, DXYZ and RVI](figures/portfolio/fig2_premium_to_nav.png)

Each panel has its own scale, because the numbers are far apart.

- **VCX** reached +1,981% in its first week of trading.
- **DXYZ** reached +541% in July 2025. That is the highest point in my sample, which starts in mid-2025. In April 2024, soon after listing, DXYZ traded near $100 against a NAV under $5.
- **RVI** traded at about three times NAV in May 2026 (+205%, against its IPO NAV of about $24.15).

All three then fell. On 3 December 2026, VCX was 30% below NAV, DXYZ 32% and RVI 34%. RVII, with no AI lab, was 42% below; it only listed in August, so it shows where these funds end up, not a control for the collapse.

The premium alone does not show that buyers overpaid. NAV is set by the manager once a quarter. If Anthropic doubled between quarter ends, a premium to a stale NAV could be fair. To check, I needed a daily value for the private holdings.

## How I built the data

Every input is public and free.

- **Prices.** I took daily closes from Yahoo's public chart endpoint, about 15,300 rows. They cover the funds, the two labs after listing (SPCX and ANT), and controls: QQQ, SPY and three non-AI funds.
- **Perps.** Hyperliquid lets third parties list perpetual futures on private companies, and two of these quote the company's valuation directly, in billions of dollars:
  - Ventuals: `vntl:ANTHROPIC`, `vntl:OPENAI` and `vntl:SPACEX`, until the protocol shut down on 15 June 2026.
  - EntropyIO: `io:ANTH` from 19 August and `io:OAI` from 2 September.

  I pulled daily candles from Hyperliquid's info API. That gives 213 Anthropic, 206 OpenAI and 265 SpaceX perp-days. For SpaceX after its IPO, I use the SPCX share price times 13.08 billion shares.
- **NAVs.** No fund publishes a daily NAV. I collected 18 NAV observations from SEC filings and fund reports, each with the date it became public: quarter-end NAVs, a tender-offer NAV and IPO NAVs. Prices can only respond to a NAV once it is public, so every series uses the last NAV published by that day.
- **Holdings.**
  - DXYZ's weights came from Wayback Machine captures of its holdings page. Of 64 captures listed, 59 downloaded and 27 contain the "Summary of Portfolio Economic Exposure" table. I parsed that table and the as-of date printed under it.
  - VCX and RVI weights came from their annual and semi-annual reports.
- **One gap.** SEC's filing archive requires a contact address in automated requests, which I did not send, so I could not parse the funds' N-PORT holdings files.

## The model

The idea is to mark each fund's holdings to market every day, starting from its last published NAV. I call this the look-through NAV:

```
LT_NAV(t) = NAV(q) × [ 1 + Σ_lab  w_lab × ( V_lab(t) / V_lab(q) − 1 ) ]
```

The terms are:

- `NAV(q)` is the last published NAV, and `q` is its as-of date.
- `w_lab` is the lab's portfolio weight.
- `V_lab(q)` is the value the manager put on the lab at `q`.
- `V_lab(t)` is the perp's valuation today.

If Anthropic is 20% of the fund and the perp is up 50% since `q`, the look-through NAV is 10% above the reported one.

For `V_lab(q)` I use the last funding round, with two exceptions:

- **SpaceX.** After SpaceX merged with xAI in February, I use the combined $1.25 trillion. The weights, the perp and the IPO share count all refer to the combined company.
- **VCX's Anthropic stake.** VCX's filings show the stake rising only from $112 million to $174 million in the quarter of the $965 billion Series H. That is a mark of about $590 billion, not $965 billion. The mark stayed there at 30 September.

To get the implied value, I set VCX's share price equal to its look-through NAV, hold OpenAI and SpaceX at their perp values, and solve for Anthropic:

```
V_Anthropic*(t) = V_Anthropic(q) × [ 1 + ( P(t)/NAV(q) − 1 − other(t) ) / w_Anthropic ]
```

Here `other(t)` is the weighted change in OpenAI and SpaceX. Anthropic was between 16.5% and 22.4% of VCX. A premium on the whole fund gets divided by that small weight, so the implied value gets very large. This is the "stub value" calculation of Lamont and Thaler (2003, *Journal of Political Economy*), applied to a private holding.

## What the price implied

Back to the first chart.

- **25 March.** VCX's price implied $45.7 trillion for Anthropic. The perp said $0.6 trillion, and the last funding round had valued Anthropic at $380 billion.
- **Before the SpaceX IPO.** Over the 59 trading days before the listing, the median implied value was $14.9 trillion. The perp median was $1.09 trillion.

The ratio of implied value to perp value shows how far the fund's price had drifted from its holdings.

- Its monthly median fell from 35.8 in March to 0.70 in September and 0.20 in November.
- From 19 November, the day Anthropic listed, the implied value was negative on 10 trading days: VCX traded below the value of its other holdings alone.
- The late-2026 numbers depend on VCX's Anthropic mark. With the $965 billion round as the mark, September's median ratio is 1.15 instead of 0.70, and the implied value stays below the perp from 6 October instead of 9 September. With a $433 billion mark (the SaxeCap vehicle alone rose 14%, from $112.4 million to $128.2 million, and 380 × 1.14 = 433), it is 0.51. The spring numbers do not change.

The obvious objection is that a small weight, a quarterly NAV and a thin perp make the number fragile. That is right. It is why I read $45.7 trillion as a measure of how far the price drifted, not as anyone's belief about Anthropic. I tested the inputs:

| Change to the 25 March inputs | Implied value | Times the perp |
|---|---|---|
| None | $45.7 trillion | 76 |
| Anthropic weight 22.4% (VCX's highest) instead of 16.5% | $33.8 trillion | 56 |
| Anthropic marked at a 22.1% discount, the largest marketability discount in VCX's filings | $35.6 trillion | 59 |
| Anthropic marked at 61% of the round, the share VCX used at 30 June ($232 billion) | $28.0 trillion | 47 |
| Weight 22.4% and the 22.1% discount together | $26.3 trillion | 44 |
| The 31 March NAV ($18.97) instead of the published one | $43.9 trillion | 73 |

None of these brings the number near the perp. The number is mostly the premium divided by the weight; the perp barely enters it. The perp itself was thin that day, with a close of $600 billion on a small volume. Pinning the premium on Anthropic is itself a choice. Spread it over the whole fund instead, and VCX traded at 17 times its perp look-through NAV on 25 March. Every holding would have to be worth 17 times its mark. Marking the labs to the perps lowers VCX's peak premium only from +1,981% to +1,613%. The single-day peak also came on the fund's fifth day of trading, when most shares were locked up; the day before gives 66 times the perp and the day after 56 times. The 59-day median, about 16 times, is the steadier number.

Others have done this arithmetic before me. Financial Samurai (20 November 2026), for example, backed an Anthropic value of about $623 billion out of VCX at $14.30. What this post adds is a daily series against a traded perp, on publication-dated NAVs.

## Did the listings end it?

A natural story is that the premium was a price for access. Once SpaceX and Anthropic listed and you could buy them directly, there was no reason to pay up for a fund.

The timing fits, and the evidence is weaker than I first said:

- In the 20 trading days around SpaceX's first trade on 12 June, all three funds fell against QQQ.
- DXYZ's fall ranks in the bottom 0.3% of 20-day windows since June 2025, and in the bottom 4.1% since its 2024 listing. These windows overlap, so the rank rests on few independent observations. It is driven by one day: DXYZ fell 25.1% on the IPO day.
- Three non-AI funds (a BDC ETF and two closed-end funds) ranked between the 71st and 74th percentile.

How much of the fall came before the listing depends on how you measure it. Each fund hit a spring high: VCX on 21 May, a day after SpaceX's public S-1 filing; DXYZ on 11 May; RVI on 13 May. Measured from those highs to 3 December:

- **In premium points,** about 60% of the drop came before 11 June (VCX 62%, DXYZ 60%, RVI 63%).
- **In log price-to-NAV terms,** less than half did (VCX 29%, DXYZ 42%, RVI 45%).

The S-1 was itself listing news, so a fall after it fits an access story too.

Two facts still sit badly with a pure access story. First, RVI held no SpaceX at all and fell anyway, although it did hold OpenAI. Second, on the IPO day itself, DXYZ fell 25.1%, VCX rose 6.3% and RVI fell 3.0%. The size of the fall does not line up with how much SpaceX each fund held. The same happened at the Anthropic listing: VCX and DXYZ each held about 21% Anthropic, yet over the next ten trading days VCX fell 30% against QQQ while DXYZ rose 1.4%.

With three funds, I cannot separate an access effect from the end of a broad retail run. Two other things fall in the same window: VCX's lock-up expired around mid-August, and both DXYZ and VCX sold new shares.

## What prices did when NAVs were updated

If a fund's price tracks its holdings at a steady premium, it should rise when the manager publishes a higher NAV. That holds for the part of the higher NAV that is news. The next chart puts 21 such days on one plot: 11 NAV publications and 10 funding rounds or tenders of a held lab. (RVI's first NAV after its IPO is left out: the fall from the IPO NAV was fees, not a re-mark.)

![Price reaction to NAV re-marks and funding rounds](figures/portfolio/fig3_remarks_vs_price.png)

The horizontal axis is how much the news changed NAV. The vertical axis is the fund's return against QQQ over that day and the next.

**NAV publications.** Across the 11 NAV publications, NAV rose 24.2% on average. The price fell 5.1% (95% interval −9.1% to −1.1%, treating events as independent, which they are not quite). Three things weaken that comparison:

- **Much of the NAV change was not news.** Funding rounds had been public for weeks. Count as news only the part of the NAV change that public rounds did not predict: it averaged +13.7%. This benchmark marks labs at their rounds, which overstates the news for VCX, which marks below its rounds.
- **The response to news is not pinned down.** Price reactions rose with that news, with a slope of 0.19. With robust standard errors the 95% interval runs from −0.03 to +0.42, and with a separate intercept for each fund the slope is 0.13 (SE 0.09). I cannot tell a weak response from none.
- **The mean is not unusual for these funds.** Days of the same funds drawn at random gave a lower mean than −5.1% in 11% of draws. The mean also depends on the window: +1.9% on the publication day alone, −8.3% over days 0 to 2. I do not know whether each NAV came out during or after trading hours.

**Funding rounds.** The round events say even less. Dated at the round's announcement, the mean reaction was −3.0% (95% interval −9.0% to +3.0%). For three rounds, talks at about the final valuation were reported weeks earlier. Dated at those first reports, the mean is +4.1%. Four of the five rounds with a traded perp priced below the perp's close the day before (counting SpaceX's February merger at its own $1,000 billion); Anthropic's Series H was a third below. Against the perp, the Anthropic and SpaceX-merger rounds were clearly bad news (−33% and −19%); the OpenAI rounds were 6% and 8% below.

So the US funds' prices did not rise with NAV publications on average, but with 11 events across three thin funds this is not distinguishable from ordinary days. I would not call it a finding.

I first thought London-listed investment trusts showed the same thing. They do not. These trusts publish a NAV every business day, and three Baillie Gifford trusts held about 17% to 23% of their portfolios in SpaceX at the listing.

![UK trusts' NAV and share price, March to July 2026](figures/portfolio/fig4_uk_trusts_spacex.png)

Take Scottish Mortgage:

| Period | NAV | Share price |
|---|---|---|
| 3 March to 20 May (public S-1) | +8.8% | +22.6% |
| 20 May to 15 June (second trading day) | +15.6% | −1.4% |
| 3 March to 10 July, whole period | +19.9% | +23.2% |

All changes are log changes. The share price rose first and the NAV followed: the NAV caught up in steps on 3, 12 and 15 June as SpaceX was re-marked, while the price stood still.

- **The premium.** Scottish Mortgage's log premium went from −8.6% on 3 March to +5.3% by 20 May, then fell to −11.7% by 15 June. On the 41 days of 2025 with both a price and a daily NAV in my data, it averaged −10.8%, with a standard deviation of 1.7.
- **Against the re-marked NAV.** Price the 20 May share against the 15 June NAV, after the re-mark, and the log premium is −10.3%, near the 2025 average. That counts all of the NAV's gain to 15 June as the re-mark; the Nasdaq-100 in sterling also rose 4.3% in that window, so a few points of premium remain. Most, not all, of the spring "premium" was the NAV lagging a re-mark the market expected: on 20 May the Hyperliquid perp on SpaceX's listed shares already closed at $200.9, above SPCX's $192.50 close on 15 June.
- **Baillie Gifford US Growth** looks the same: price +22.9% against NAV +8.2% before the S-1, then price −3.9% against NAV +12.8% to 15 June. Its 20 May price against the 15 June NAV gives −6.7%, against a 2025 average of −8.9%.
- **Edinburgh Worldwide** was different. It already traded at a premium in March, and over the whole period its price lagged its NAV by about 7 points. Its 20 May price against the 15 June NAV gives −16.1%, well below its 2025 average of −6.1%: its price did not anticipate the re-mark.
- **The controls.** Trusts with little or no SpaceX (Monks, about 2%; Pacific Horizon; Baillie Gifford European Growth) saw almost no change in their discounts over the listing window.
- **The start date matters.** SMT's daily NAV series has a gap from December to 3 March. Starting on 15 April instead, its price rose 4.0% to 10 July against NAV +12.9%.

So at two of the three London trusts, Scottish Mortgage and US Growth, the share prices moved ahead of the managers' re-marks of SpaceX; at Edinburgh Worldwide they did not, and the result depends on the start date. How much of that was anticipation and how much a premium that later faded cannot be separated with one listing. Either way, these trusts do not show prices ignoring NAV.

## Limits

- **Few funds, sparse NAVs.** There are four US funds with 18 NAV observations, and only one listing that mattered for the UK trusts.
- **Noisy tracking tests.** Tests of whether fund returns track holdings returns are too noisy to rely on:
  - DXYZ's weekly beta on its holdings is 1.18 (SE 1.36).
  - RVI's daily beta is 6.1 (SE 1.8).
  - VCX's weekly beta on Anthropic's perp alone is −1.2 (SE 0.3).

  With this many tests on so few weeks, I do not read any of them as a finding.
- **Manager marks and other holdings.** I see the managers' marks only quarterly, and for most holdings I assume the last round. VCX's filings show it marked Anthropic well below the Series H, and I use that mark. For DXYZ and RVI I could not check. Holdings other than the three labs are held flat between NAVs; Databricks, 12% to 16% of VCX, was re-priced up 40% in July, which would lower the late-2026 implied values further. The perps quote the company's equity value, while the funds' stakes sit in vehicles that charge fees.
- **Share issuance.** DXYZ started a $1 billion at-the-market share sale on 26 May, inside the SpaceX window, and VCX started one in September. New supply could explain part of the fall in premiums.
- **The perp gap.** No Anthropic perp traded between 15 June and 19 August 2026, and no OpenAI perp until 2 September. Across the gap I carry the last perp price forward.
- **The press got there first.** Bloomberg, PitchBook and Morningstar covered the premiums and their collapse. What this adds is the daily look-through NAV on publication-dated NAVs and the implied value against a traded perp.

## What I take from it

The implied value turns a closed-end fund premium into a number people can check against something else. At its peak, VCX's price could only be justified by an Anthropic worth about 76 times what a perp said. Under the input changes in the table it ranges from 44 to 76 times. Over the 59 days before the SpaceX listing, the median was about 16 times.

The funds then fell to ordinary discounts. Part of the fall came before the listings and part after, and I cannot pin it on the listings alone. When the US funds published new NAVs, their prices did not rise on average, but there are too few events to say more. At two of the three UK trusts, which publish daily NAVs, prices moved ahead of the managers' re-marks. On this evidence I would not claim that markets ignore NAV updates.
