# Results: what public markets pay for private AI (pilot, run 2026-12-07)

## Data coverage
| fund   | first               | last                |   fund_days |   nav_obs |
|:-------|:--------------------|:--------------------|------------:|----------:|
| DXYZ   | 2025-06-30 00:00:00 | 2026-12-03 00:00:00 |         361 |         7 |
| RVI    | 2026-03-06 00:00:00 | 2026-12-03 00:00:00 |         189 |         4 |
| RVII   | 2026-08-13 00:00:00 | 2026-12-03 00:00:00 |          79 |         3 |
| VCX    | 2026-03-19 00:00:00 | 2026-12-03 00:00:00 |         180 |         4 |

Perp-valuation days on US trading days: Anthropic 213, OpenAI 206, SpaceX 265 (SpaceX after 2026-06-12 = SPCX close x 13.08bn shares). Gaps: Anthropic and OpenAI perps stop 2026-06-15 (Ventuals shut down) and restart 2026-08-19 / 2026-09-02 (EntropyIO).
NAV is quarterly for every fund (no fund publishes a daily NAV), published 6 to 60 days after quarter end.

## Premium levels
Highest closing premium on the reported NAV, and the same day's premium on the perp look-through NAV:
| fund   | date                |   price |   nav_published |   prem_reported |   prem_adj_perp |
|:-------|:--------------------|--------:|----------------:|----------------:|----------------:|
| DXYZ   | 2025-07-10 00:00:00 |   40.42 |            6.31 |           5.406 |         nan     |
| RVI    | 2026-05-13 00:00:00 |   73.71 |           24.15 |           2.052 |           2.052 |
| RVII   | 2026-09-04 00:00:00 |   25    |           25    |           0     |           0     |
| VCX    | 2026-03-25 00:00:00 |  380    |           18.26 |          19.811 |          16.125 |

Latest day:
| fund   | date                |   price |   nav_published |   prem_reported |   prem_adj_round |   prem_adj_perp |
|:-------|:--------------------|--------:|----------------:|----------------:|-----------------:|----------------:|
| VCX    | 2026-12-03 00:00:00 |   15.61 |           22.33 |          -0.301 |           -0.489 |          -0.568 |
| DXYZ   | 2026-12-03 00:00:00 |   26.15 |           38.32 |          -0.318 |           -0.416 |          -0.485 |
| RVI    | 2026-12-03 00:00:00 |   19.4  |           29.2  |          -0.336 |           -0.363 |          -0.368 |
| RVII   | 2026-12-03 00:00:00 |   13.39 |           23.21 |          -0.423 |           -0.423 |          -0.423 |

VCX-implied Anthropic value (sets VCX price = look-through NAV, OpenAI/SpaceX at perp): peak $45.7T on 2026-03-25 (perp $600bn, last round $380bn, fund mark basis $380bn).
- 2026-03-19: implied $7,421bn vs perp $596bn vs last round $380bn
- 2026-04-22: implied $9,365bn vs perp $1,146bn vs last round $380bn
- 2026-06-11: implied $12,703bn vs perp $1,670bn vs last round $965bn
- 2026-09-08: implied $2,341bn vs perp $2,191bn vs last round $965bn
- 2026-11-18: implied $458bn vs perp $1,718bn vs last round $1,500bn
- 2026-12-03: implied $-370bn vs perp $2,161bn vs last round $1,500bn
Median before the SpaceX IPO (59 days): implied $14,854bn vs perp $1,090bn. Days with implied value <= 0 (VCX below the value of its other holdings): 10, first 2026-11-19.
Monthly median of implied / perp: 2026-03: 35.84, 2026-04: 9.03, 2026-05: 21.20, 2026-06: 9.77, 2026-08: 1.53, 2026-09: 0.70, 2026-10: 0.41, 2026-11: 0.20, 2026-12: -0.15
VCX Anthropic mark variant, filed mark (main): Sep median implied/perp 0.70, Nov 0.20; implied stays below the perp from 2026-09-09.
VCX Anthropic mark variant, round mark ($965bn): Sep median implied/perp 1.15, Nov 0.32; implied stays below the perp from 2026-10-06.
VCX Anthropic mark variant, $433bn mark: Sep median implied/perp 0.51, Nov 0.14; implied stays below the perp from 2026-08-28.
Ex-post version (latest quarter-end NAV even if not yet published): peak $45.7T on 2026-03-25; median before the SpaceX IPO $14,721bn.
Sensitivity of the 2026-03-25 value (base: NAV $18.26, Anthropic weight 16.5%, mark $380bn): weight 22.4% (VCX's highest) -> $33.8T; mark at a 22.1% discount ($296bn) -> $35.6T; NAV $18.97 (31 Mar, published 1 Jun) -> $43.9T (other labs held fixed).
More sensitivity: Anthropic marked at the same share of the round as VCX's Q2 mark (590/965 x $380bn = $232bn) -> $28.0T; weight 22.4% and a 22.1% discount together -> $26.3T; perp that day $600bn. Day before / after: 2026-03-23 $22.0T (37x perp), 2026-03-24 $37.5T (66x perp), 2026-03-25 $45.7T (76x perp), 2026-03-26 $30.8T (56x perp), 2026-03-27 $19.6T (36x perp)
Spreading the premium over all of VCX instead: the price was 17.1x the perp look-through NAV on that day, so every holding would have to be worth 17.1x its mark.

## K1: premia around the SpaceX IPO (2026-06-12) and the Anthropic IPO (2026-11-19)
Premium measured against the fixed pre-event quarter-end NAV, so the change is a price change. 'adj' = premium on the perp look-through NAV. Windows: mean over trading days [-k,-1] vs [0,k-1]. Relative return = log(P_f/P_QQQ) from day -1 to day k-1.
| event         |   k | fund   |   n_post |   rel_logret |   w_lab |   prem_pre |   prem_post |   adj_pre |   adj_post |   d_prem |   d_adj |
|:--------------|----:|:-------|---------:|-------------:|--------:|-----------:|------------:|----------:|-----------:|---------:|--------:|
| SpaceX IPO    |  20 | VCX    |       20 |       -0.595 |   0.04  |      9.628 |       3.491 |     5.929 |      1.738 |   -6.137 |  -4.191 |
| SpaceX IPO    |  20 | DXYZ   |       20 |       -0.358 |   0.145 |      0.959 |       0.078 |     0.206 |     -0.376 |   -0.881 |  -0.582 |
| SpaceX IPO    |  20 | RVI    |       20 |       -0.168 |   0     |      0.998 |       0.464 |     0.895 |      0.378 |   -0.533 |  -0.517 |
| SpaceX IPO    |  20 | XOVR   |       20 |        0.014 | nan     |    nan     |     nan     |   nan     |    nan     |  nan     | nan     |
| SpaceX IPO    |  10 | VCX    |       10 |       -0.391 |   0.04  |      7.705 |       4.028 |     4.349 |      2.057 |   -3.677 |  -2.292 |
| SpaceX IPO    |  10 | DXYZ   |       10 |       -0.414 |   0.145 |      0.723 |       0.103 |     0.007 |     -0.367 |   -0.62  |  -0.373 |
| SpaceX IPO    |  10 | RVI    |       10 |       -0.065 |   0     |      0.744 |       0.584 |     0.643 |      0.49  |   -0.16  |  -0.153 |
| SpaceX IPO    |  10 | XOVR   |       10 |       -0.006 | nan     |    nan     |     nan     |   nan     |    nan     |  nan     | nan     |
| Anthropic IPO |  10 | VCX    |       10 |       -0.351 |   0.214 |      0.005 |      -0.266 |    -0.309 |     -0.491 |   -0.271 |  -0.182 |
| Anthropic IPO |  10 | DXYZ   |       10 |        0.014 |   0.209 |     -0.332 |      -0.353 |    -0.456 |     -0.469 |   -0.021 |  -0.013 |
| Anthropic IPO |  10 | RVI    |       10 |       -0.051 |   0     |     -0.168 |      -0.242 |    -0.208 |     -0.275 |   -0.073 |  -0.067 |
| Anthropic IPO |  10 | RVII   |       10 |       -0.017 |   0     |     -0.362 |      -0.439 |    -0.362 |     -0.439 |   -0.077 |  -0.077 |
| Anthropic IPO |  10 | XOVR   |       10 |       -0.001 | nan     |    nan     |     nan     |   nan     |    nan     |  nan     | nan     |
VCX: pre-IPO peak close 289.51 on 2026-05-21; close 2026-06-11 122.34 (-57.7% from peak); close 2026-06-12 130.00 (+6.3% on IPO day)
DXYZ: pre-IPO peak close 71.24 on 2026-05-11; close 2026-06-11 38.70 (-45.7% from peak); close 2026-06-12 28.97 (-25.1% on IPO day)
RVI: pre-IPO peak close 73.71 on 2026-05-13; close 2026-06-11 36.35 (-50.7% from peak); close 2026-06-12 35.25 (-3.0% on IPO day)
XOVR is an ETF (creations keep it at NAV); it has no NAV series here, so only its relative return is shown.

## K2: does the fund price track its holdings' value?
h = sum over labs of (holding weight x perp log return). If price follows look-through value at a stable premium, the beta on h is 1. Controls: QQQ. HAC standard errors. Daily model adds h(t-1) because perps close at ~20:00 ET.
| freq   | fund   |   n |   beta_h |    se |   t_vs0 |   t_vs1 |   beta_qqq |    r2 |   mean_w_ai |
|:-------|:-------|----:|---------:|------:|--------:|--------:|-----------:|------:|------------:|
| D      | VCX    | 122 |   -0.512 | 1.072 |  -0.478 |  -1.41  |      2.068 | 0.07  |       0.334 |
| D      | DXYZ   | 202 |    0.127 | 0.433 |   0.293 |  -2.016 |      0.969 | 0.066 |       0.311 |
| D      | RVI    | 104 |    6.056 | 1.847 |   3.278 |   2.737 |      1.036 | 0.222 |       0.109 |
| W      | VCX    |  25 |   -2.621 | 2.125 |  -1.233 |  -1.704 |      3.339 | 0.178 |       0.334 |
| W      | DXYZ   |  42 |    1.185 | 1.362 |   0.87  |   0.135 |      0.483 | 0.093 |       0.311 |
| W      | RVI    |  22 |    2.551 | 1.886 |   1.353 |   0.822 |      0.965 | 0.204 |       0.109 |

Lab by lab (weekly; fund return on each perp's return + QQQ). A fundamentals-only price gives beta = weight.
| fund   | lab       |   n |   beta |    se |   mean_weight |
|:-------|:----------|----:|-------:|------:|--------------:|
| VCX    | Anthropic |  25 | -1.185 | 0.326 |         0.192 |
| VCX    | OpenAI    |  25 |  0.162 | 0.223 |         0.107 |
| VCX    | SpaceX    |  25 |  3.107 | 1.01  |         0.034 |
| DXYZ   | Anthropic |  41 | -0.286 | 0.271 |         0.11  |
| DXYZ   | OpenAI    |  41 |  0.048 | 0.152 |         0.061 |
| DXYZ   | SpaceX    |  41 |  0.775 | 0.304 |         0.141 |

Common factor: weekly residuals after removing h and QQQ (RVII: QQQ only).
|      |   VCX |   DXYZ |   RVI |   RVII |
|:-----|------:|-------:|------:|-------:|
| VCX  |  1    |   0.64 |  0.62 |   0.04 |
| DXYZ |  0.64 |   1    |  0.43 |  -0.07 |
| RVI  |  0.62 |   0.43 |  1    |   0.27 |
| RVII |  0.04 |  -0.07 |  0.27 |   1    |

Overlapping weeks:
|      |   VCX |   DXYZ |   RVI |   RVII |
|:-----|------:|-------:|------:|-------:|
| VCX  |    25 |     25 |    25 |     13 |
| DXYZ |    25 |     42 |    27 |     13 |
| RVI  |    25 |     27 |    27 |     13 |
| RVII |    13 |     13 |    13 |     16 |

VCX residual on DXYZ residual: beta 0.91 (t 3.70), n = 25 weeks.
RVII (no AI labs) residual on RVI residual: beta 0.32 (t 0.92), n = 13 weeks.

## K3: does the price move when the private value moves, or when the NAV is published?
AR = fund log return minus QQQ log return, summed over trading days [0,+1]. 'Implied NAV move' = weight x (new round / old round - 1) for round events, or the published NAV change.
| fund   | type            | what                        |   implied_nav_move |   nav_surprise | day0       |   AR_0_1 |   AR_m5_m1 |      z |
|:-------|:----------------|:----------------------------|-------------------:|---------------:|:-----------|---------:|-----------:|-------:|
| DXYZ   | NAV published   | NAV 2025-06-30 6.31->6.92   |              0.097 |          0.097 | 2025-08-08 |   -0.087 |      0.035 | -0.694 |
| DXYZ   | OpenAI tender   | OpenAI $300bn->$500bn       |              0.037 |        nan     | 2025-10-02 |    0.042 |      0.051 |  0.337 |
| DXYZ   | NAV published   | NAV 2025-09-30 6.92->11.37  |              0.643 |          0.643 | 2025-11-05 |    0.014 |      0.021 |  0.114 |
| DXYZ   | SpaceX tender   | SpaceX $400bn->$800bn       |              0.233 |        nan     | 2025-12-15 |   -0.232 |      0.386 | -1.848 |
| DXYZ   | SpaceX round    | SpaceX $800bn->$1000bn      |              0.04  |        nan     | 2026-02-02 |   -0.026 |      0.131 | -0.209 |
| DXYZ   | NAV published   | NAV 2025-12-31 11.37->19.93 |              0.753 |          0.381 | 2026-02-11 |   -0.01  |     -0.044 | -0.078 |
| DXYZ   | OpenAI round    | OpenAI $500bn->$852bn       |              0.041 |        nan     | 2026-03-31 |    0.043 |      0.148 |  0.346 |
| DXYZ   | NAV published   | NAV 2026-03-31 19.93->24.56 |              0.232 |          0.168 | 2026-05-11 |   -0.017 |      0.399 | -0.132 |
| DXYZ   | Anthropic round | Anthropic $380bn->$965bn    |              0.279 |        nan     | 2026-05-28 |   -0.027 |      0.055 | -0.213 |
| DXYZ   | NAV published   | NAV 2026-06-30 24.56->34.30 |              0.397 |          0.003 | 2026-08-28 |   -0.091 |      0.007 | -0.723 |
| DXYZ   | OpenAI round    | OpenAI $852bn->$1250bn      |              0.06  |        nan     | 2026-11-06 |    0.052 |     -0.05  |  0.413 |
| DXYZ   | NAV published   | NAV 2026-09-30 34.30->38.32 |              0.117 |          0.131 | 2026-11-16 |    0.035 |      0.047 |  0.276 |
| RVI    | NAV published   | NAV 2026-06-30 24.05->25.02 |              0.04  |          0.04  | 2026-08-21 |   -0.005 |     -0.036 | -0.059 |
| RVI    | OpenAI round    | OpenAI $852bn->$1250bn      |              0.044 |        nan     | 2026-11-06 |   -0.018 |     -0.043 | -0.21  |
| RVI    | NAV published   | NAV 2026-09-30 25.02->29.20 |              0.167 |          0.168 | 2026-11-20 |   -0.047 |     -0.005 | -0.549 |
| VCX    | OpenAI round    | OpenAI $500bn->$852bn       |              0.087 |        nan     | 2026-03-31 |   -0.01  |     -0.495 | -0.053 |
| VCX    | Anthropic round | Anthropic $380bn->$965bn    |              0.254 |        nan     | 2026-05-28 |   -0.094 |     -0.047 | -0.485 |
| VCX    | NAV published   | NAV 2026-03-31 18.26->18.97 |              0.039 |         -0.045 | 2026-06-01 |   -0.102 |     -0.349 | -0.526 |
| VCX    | NAV published   | NAV 2026-06-30 18.97->21.70 |              0.144 |         -0.11  | 2026-08-28 |   -0.161 |      0.033 | -0.833 |
| VCX    | OpenAI round    | OpenAI $852bn->$1250bn      |              0.041 |        nan     | 2026-11-06 |   -0.032 |     -0.103 | -0.167 |
| VCX    | NAV published   | NAV 2026-09-30 21.70->22.33 |              0.029 |          0.033 | 2026-11-27 |   -0.088 |     -0.214 | -0.454 |

K3 summary: mean AR[0,1] with 95% t-interval; gap = AR minus the NAV move (0 if price moves one for one); random_day_pct = share of random-day draws (same funds, same counts) with a lower mean AR.
| events                |   n |   mean_nav_move |   mean_AR |   ci_lo |   ci_hi |   gap_vs_one_for_one |   gap_ci_lo |   gap_ci_hi |   random_day_pct |   n_positive |
|:----------------------|----:|----------------:|----------:|--------:|--------:|---------------------:|------------:|------------:|-----------------:|-------------:|
| NAV published         |  11 |           0.242 |    -0.051 |  -0.091 |  -0.011 |               -0.292 |      -0.45  |      -0.135 |            0.111 |            2 |
| NAV published: DXYZ   |   6 |           0.373 |    -0.026 | nan     | nan     |              nan     |     nan     |     nan     |          nan     |            2 |
| NAV published: RVI    |   2 |           0.104 |    -0.026 | nan     | nan     |              nan     |     nan     |     nan     |          nan     |            0 |
| NAV published: VCX    |   3 |           0.071 |    -0.117 | nan     | nan     |              nan     |     nan     |     nan     |          nan     |            0 |
| round or tender       |  10 |           0.112 |    -0.03  |  -0.09  |   0.03  |               -0.142 |      -0.262 |      -0.022 |            0.282 |            3 |
| round or tender: DXYZ |   6 |           0.115 |    -0.025 | nan     | nan     |              nan     |     nan     |     nan     |          nan     |            3 |
| round or tender: RVI  |   1 |           0.044 |    -0.018 | nan     | nan     |              nan     |     nan     |     nan     |          nan     |            0 |
| round or tender: VCX  |   3 |           0.127 |    -0.045 | nan     | nan     |              nan     |     nan     |     nan     |          nan     |            0 |

Round events dated at the first press report of talks (3 rounds; 6 of 10 fund-events move): mean AR[0,1] +0.041, corr(AR, implied move) 0.67.
Window sensitivity:
| window   | events          |   mean_AR |   median_AR |
|:---------|:----------------|----------:|------------:|
| [0,0]    | NAV published   |     0.019 |      -0.012 |
| [0,0]    | round or tender |    -0.003 |       0.007 |
| [0,1]    | NAV published   |    -0.051 |      -0.047 |
| [0,1]    | round or tender |    -0.03  |      -0.022 |
| [0,2]    | NAV published   |    -0.083 |      -0.082 |
| [0,2]    | round or tender |    -0.024 |      -0.028 |
| [-1,1]   | NAV published   |    -0.044 |      -0.058 |
| [-1,1]   | round or tender |    -0.073 |      -0.054 |

NAV surprise (published NAV vs previous NAV re-marked to public rounds at the new quarter end): mean +0.137; AR minus surprise -0.188 (95% CI -0.307 to -0.069); slope of AR on surprise 0.19 (OLS se 0.07; HC3 se 0.12, 95% CI -0.03 to +0.42; n = 11). With fund fixed effects: 0.13 (HC3 se 0.09).
Rounds against the perp close the day before (raw perp and round values; SpaceX Feb = standalone $1,000bn vs the pre-merger perp):
| lab       | date       |   round_bn |   perp_day_before |   diff |
|:----------|:-----------|-----------:|------------------:|-------:|
| Anthropic | 2026-05-28 |        965 |           1440    | -0.33  |
| SpaceX    | 2025-12-13 |        800 |            734.61 |  0.089 |
| SpaceX    | 2026-02-02 |       1000 |           1239.8  | -0.193 |
| OpenAI    | 2026-03-31 |        852 |            902.74 | -0.056 |
| OpenAI    | 2026-11-06 |       1250 |           1351.4  | -0.075 |

NAV published: n = 11, mean AR[0,1] = -0.051, mean implied NAV move = 0.242, corr(AR, implied move) = 0.37

round or tender: n = 10, mean AR[0,1] = -0.030, mean implied NAV move = 0.112, corr(AR, implied move) = -0.65

## K4: placebo dates and placebo funds
Statistic: relative log return vs QQQ from day -1 to day +19 (k = 20) around each date. Placebo distribution = the same statistic on every other trading date in the fund's sample with a full window.
| fund   | event      |   stat |   placebo_mean |   placebo_sd |   pct_rank |   n_placebo |   pct_rank_full_history |   n_placebo_full |
|:-------|:-----------|-------:|---------------:|-------------:|-----------:|------------:|------------------------:|-----------------:|
| VCX    | SpaceX IPO | -0.595 |         -0.101 |        0.473 |      0.075 |         120 |                   0.075 |              120 |
| DXYZ   | SpaceX IPO | -0.358 |         -0.001 |        0.198 |      0.003 |         320 |                   0.041 |              616 |
| RVI    | SpaceX IPO | -0.168 |          0.04  |        0.214 |      0.039 |         129 |                   0.039 |              129 |
| XOVR   | SpaceX IPO |  0.014 |         -0.01  |        0.038 |      0.75  |         320 |                   0.731 |              924 |
| BIZD   | SpaceX IPO | -0.004 |         -0.032 |        0.067 |      0.709 |         320 |                   0.675 |              924 |
| PDI    | SpaceX IPO |  0.006 |         -0.03  |        0.064 |      0.741 |         320 |                   0.739 |              924 |
| NUV    | SpaceX IPO |  0.011 |         -0.018 |        0.057 |      0.728 |         320 |                   0.784 |              924 |
| ARKK   | SpaceX IPO |  0.044 |         -0.006 |        0.068 |      0.8   |         320 |                   0.759 |              924 |

Anthropic IPO with k = 10 (day -1 to +9):
| fund   |   stat |   placebo_sd |      z |   pct_rank |   n_placebo |
|:-------|-------:|-------------:|-------:|-----------:|------------:|
| VCX    | -0.351 |        0.364 | -0.575 |      0.258 |         155 |
| DXYZ   |  0.014 |        0.163 |  0.211 |      0.71  |         355 |
| RVI    | -0.051 |        0.187 | -0.217 |      0.402 |         164 |
| RVII   | -0.017 |        0.068 |  0.618 |      0.778 |          54 |
| XOVR   | -0.001 |        0.028 |  0.111 |      0.468 |         355 |
| BIZD   | -0.004 |        0.043 |  0.231 |      0.583 |         355 |
| PDI    |  0.005 |        0.043 |  0.457 |      0.676 |         355 |

## Power
Fund-days with a price: {'DXYZ': 361, 'RVI': 189, 'RVII': 79, 'VCX': 180}. Perp-days: {'Anthropic': np.int64(213), 'OpenAI': np.int64(206), 'SpaceX': np.int64(265)}. Weekly K2 observations: {'VCX': 25, 'DXYZ': 42, 'RVI': 22}. K3 events: 21 (11 NAV publications, 10 round events).
| test                                                        |    se |   MDE |   prior |   power |   typeS |   typeM |
|:------------------------------------------------------------|------:|------:|--------:|--------:|--------:|--------:|
| K2 beta-1 (VCX, D)                                          | 1.072 | 3.003 |   0.5   |   0.075 |   0.101 |   5.128 |
| K2 beta-1 (DXYZ, D)                                         | 0.433 | 1.213 |   0.5   |   0.211 |   0.004 |   2.187 |
| K2 beta-1 (RVI, D)                                          | 1.847 | 5.173 |   0.5   |   0.058 |   0.22  |   8.734 |
| K2 beta-1 (VCX, W)                                          | 2.125 | 5.951 |   0.5   |   0.056 |   0.25  |  10.029 |
| K2 beta-1 (DXYZ, W)                                         | 1.362 | 3.814 |   0.5   |   0.066 |   0.152 |   6.468 |
| K2 beta-1 (RVI, W)                                          | 1.886 | 5.281 |   0.5   |   0.058 |   0.224 |   8.916 |
| K1 SpaceX IPO 20-day relative return (VCX, w_SpaceX=0.040)  | 0.473 | 1.325 |   0.018 |   0.05  |   0.455 |  60.715 |
| K1 SpaceX IPO 20-day relative return (DXYZ, w_SpaceX=0.145) | 0.198 | 0.555 |   0.036 |   0.054 |   0.299 |  12.919 |
| K1 SpaceX IPO 20-day relative return (RVI, w_SpaceX=0.000)  | 0.214 | 0.598 |   0     | nan     | nan     | nan     |
K1 prior: half of the pre-IPO premium times the SpaceX weight disappears (expressed as a log price change).
