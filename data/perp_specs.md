# Hyperliquid HIP-3 private-company perps: how to map the quote to a valuation

Compiled 2026-12-04. On HIP-3, each deployer defines its own oracle and mark ([HIP-3 docs](https://hyperliquid.gitbook.io/hyperliquid-docs/hyperliquid-improvement-proposals-hips/hip-3-builder-deployed-perpetuals)).

## Summary table

| Dex:ticker | Unit of the price | Valuation mapping | Oracle / reference | Status | Confidence |
|---|---|---|---|---|---|
| vntl:ANTHROPIC, vntl:OPENAI, vntl:SPACEX | **Valuation / 1e9** ($bn) | V = price × 1e9 | ⅓ Notice + ⅔ 2h EMA of mark | Sunset 2026-06-15; OPENAI/ANTHROPIC cash-settled on 24h TWAP; SPACEX resolved at IPO | high (docs) |
| xyz:SPCX (trade.xyz) | **Per share** (expected post-IPO share price) | V = price × shares (13.08B at IPO) | Pre-IPO: own order book (no external feed), funding at 0.005 multiplier; converts to equity perp after listing | Converted to a normal equity perp after 2026-06-12 | high |
| xyz:ANT (trade.xyz) | **Per share**: "1 share of Anthropic, PBC Class A common stock (expected Nasdaq: ANT)" | V = price × fully diluted shares (≈18.1B implied by $1.5T / $83, my arithmetic) | Pre-IPO "discretionary reference price" plus order book; DefiLlama lists Pyth (probably post-conversion) | Live by 2026-10-26; converts to a standard perp after the 2026-11-19 listing | high (unit), medium (oracle) |
| para:ANTH (Paragon) | **Per share** ("priced in share price", Coin Metrics) | as for xyz:ANT | DefiLlama lists Pyth Network (snapshot 2026-11-19) | Live | medium |
| io:ANTH (EntropyIO) | **Valuation / 1e9** ($bn): "implied billions of dollars of Anthropic value" | V = price × 1e9 | RedStone; liquidity-weighted: mark leans on the order book when depth is high and on RedStone's external private-market reference when depth is thin | Launched 2026-08-24, 3x max leverage | medium-high |
| io:OAI (EntropyIO) | Assumed $bn as for io:ANTH (not documented) | V = price × 1e9 | as for io:ANTH | Crypto Briefing reports an OpenAI contract "delisted due to inactivity" before any trade. Check whether the ticker was relisted | low |

Cross-check (my arithmetic): io:ANTH ~2060 means $2.06T. xyz:ANT ~114 × ~18.1B shares ≈ $2.06T. io:OAI ~1250 means $1.25T, which matches OpenAI's 2026-11-06 round at $1.25T. So the units in the table are consistent.

## Ventuals (dex `vntl`)
- Docs, [Private Companies spec](https://docs.ventuals.com/perp-specifications/private-companies.md): "For private companies on Ventuals, you trade valuations, not shares." Price = valuation / 1e9 (example: $420.69B → 420.69).
- Oracle = ⅓ × Notice price + ⅔ × 2-hour EMA of mark, updated about every 3 s. Notice is polled at least once a minute. Notice draws on secondary transactions, bids and offers, fundraising announcements, mutual fund marks, 409A valuations, and comparable public companies. Mark is bounded to 0.8–1.2× oracle.
- IPO rule: from 9:30 ET on the first trading day, funding is 0, oracle = mark, and orders are limited to ±20%. At the 16:00 close, mark is overridden and positions are settled at **resolution = basic shares outstanding × first-day close**. SPACEX therefore resolved at the 2026-06-12 close; I did not find the printed settlement value. At 13.08B shares × $160.95 that would be ≈ 2105, if 13.08B is the basic count (my arithmetic).
- [Docs home](https://docs.ventuals.com): "As of June 15, 2026, Ventuals is sunsetting." Margin and settlement are in USDH.
- [Sunset guide](https://docs.ventuals.com/sunset-guide): OPENAI and ANTHROPIC were settled on the 24h mark TWAP (5-minute samples) from 09:30 ET 2026-06-14 to 09:30 ET 2026-06-15. **OPENAI 1,341.80 and ANTHROPIC 1,618.90.** OPENAI halted at 10:30 ET and ANTHROPIC at 11:30 ET on 2026-06-15. The index and commodity markets halted on 2026-06-18.
- **Why the delisting:** the whole protocol wound down. The only stated reason in the docs is "Because Ventuals is winding down, there is no longer a viable path to launching a value-accruing token." I found no official cause beyond that. Context:
  - On 2026-05-28 a bad off-chain data feed made SPACEX-USDH fall 45% in 30 minutes (from 2,277 to a low of 1,254), liquidating 484 users and $1.74M; Ventuals compensated traders ([The Block, 2026-05-29](https://www.theblock.co/post/402991/ventuals-to-compensate-traders-after-pre-ipo-spacex-perps-plunge-45-on-hyperliquid)).
  - Crypto Briefing (2026-06-15) calls it "shutting down under pressure" ([link](https://cryptobriefing.com/ventuals-shutdown-hip3-markets/)).
  - So the 06-12 date is the SPACEX IPO resolution, and 06-15 is the OPENAI/ANTHROPIC halt.
- DefiLlama listing: "1 OPENAI equals $1B of company valuation", 3x max leverage, $5M OI cap ([DefiLlama](https://defillama.com/rwa/asset/vntl%3AOPENAI)). DefiLlama snapshot of 2026-06-04 for ANTHROPIC: oracle ~1,427, mid ~1,665.
- [Coin Metrics (2026-06-09)](https://coinmetrics.substack.com/p/state-of-the-network-issue-367): "implied company valuation in billions of dollars (e.g., a price of 1300 means a $1.3T valuation)".

## trade.xyz (dex `xyz`)
- [Coin Metrics (2026-06-09)](https://coinmetrics.substack.com/p/state-of-the-network-issue-367): SPCX launched 2026-05-18. Its unit is the expected share price. The mark is "derived entirely from Trade.xyz's own internal orderbook" with no external feed. The contract converts to an externally priced equity perp after the IPO. CBRS was a precedent: it listed 2026-05-14.
- trade.xyz clarification of 2026-06-10 (via [OneKey](https://onekey.so/blog/ecosystem/tradexyz-responds-to-spcx-pre-ipo-pricing-why-this-per-share-perp-doesnt-depend-on-market-cap-or-total-shares-20260610104950/)): SPCX tracks "a market-implied per-share price expectation, not a company-wide valuation." Market cap and share count are not inputs.
- [Arrakis](https://arrakis.finance/blog/spcx-pre-ipo):
  - Pre-IPO funding multiplier was 0.005, which is 1% of the listed-equity standard.
  - Final pre-listing marks were $173–177, or +18.1–18.2% over the $150 open.
  - Valuation venues (Ventuals, Lighter) convert to per-share by dividing by 13.08B.
- xyz:ANT, from [Markets Media (2026-10-27)](https://www.marketsmedia.com/anthropic-pre-ipo-perpetuals-go-live/) and [Crypto Briefing (2026-11-12)](https://cryptobriefing.com/anthropic-pre-ipo-perp-premium-hyperliquid/):
  - Live by 2026-10-26 on a "discretionary reference price". It may display a reference share count and an implied market cap.
  - The unit is "synthetic exposure to the expected value of one Anthropic Class A share after the IPO." USDC margin, up to 10x.
  - Marked $103.93 on 2026-11-11, against the $70–78 range.
  - Converts to a standard perp after listing, with a 60-day grace period if the IPO slips.
- [trade.xyz pre-IPO disclaimer](https://docs.trade.xyz/legal-and-disclaimers/perpetuals-risks-and-disclaimers/pre-ipo-perpetual-markets-risks-and-disclaimers): prices "may be based on the applicable market methodology, order book activity". The market is halted and settled if the listing does not happen by the outside date. There is no public oracle-spec page for IPOPs.

## Paragon (dex `para`)
- HIP-3 venue by N8V Labs, USDC-settled. [Coin Metrics via search](https://coinmetrics.substack.com/p/state-of-the-network-issue-367): "after the S-1 document was published, Paragon and TradeXYZ sequentially launched pre-IPO markets for Anthropic priced in share price."
- DefiLlama lists the oracle provider for para:ANTH as Pyth Network ([DefiLlama](https://defillama.com/rwa/perps/contract/para:anth)).
- I found no Paragon docs page; confidence is medium. The ~115 level fits per-share: the ANT close was $97.17 on 11-19.

## EntropyIO (dex `io`)
- [RedStone blog](https://www.redstone.finance/blog/redstone-live-powers-entropy-pre-ipo-and-rwa-markets-on-hyperliquid/): the oracle is a liquidity-weighted method designed by Entropy and implemented by RedStone. It blends the order book with RedStone's external reference, and the weights depend on executable depth. "For Anthropic, the mark leans hardest on the book." Prices are pushed through a 4-of-6 multisig. The blog does not name the private-market data sources (Forge, Caplight, Augment, Notice and so on).
- DefiLlama describes it as a "private-market aggregate blended with order-book EMA, depth-gated" ([DefiLlama](https://defillama.com/rwa/asset/io%3AANTH)).
- Unit, per [crypto.news](https://crypto.news/anthropic-trades-on-hyperliquid-without-selling-a-single-share/): "implied billions of dollars of Anthropic value"; 1,950 means $1.95T. Per FalconX, it settles in cash on a trailing average of its own mark if Anthropic stays private.
- Launch 2026-08-24, 3x leverage ([Crypto Briefing](https://cryptobriefing.com/entropyio-pre-ipo-perps-hyperliquid/)). That article also says the OpenAI contract "was delisted before anyone traded it".
- I did not find an official Entropy statement on how io:ANTH handles the ANT listing; whether it converted or kept the $bn units is unknown. Since ~2060 ≈ 114 × 18.1B, it appears to still be quoted in $bn.

## Not found
- The official resolution value for vntl:SPACEX.
- Paragon and Entropy contract-spec pages.
- The trade.xyz IPOP market-spec page (the share count it displays).
- Which private-market vendors feed RedStone's Anthropic reference.
