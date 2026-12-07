"""Private AI premia pilot: look-through NAV, kill tests K1-K4, power. One command:

    python3 code/analysis.py

Inputs (built by fetch_prices.py, fetch_perps.py, fetch_wayback.py + parse_wayback.py, and hand-entered
files with a source on every row): data/prices.csv, data/perps_daily.csv, data/nav_obs.csv,
data/holdings.csv, data/private_rounds.csv.
Outputs: output/*.csv, output/results.md, figures/*.png.
"""
import pathlib
import numpy as np
import pandas as pd
import statsmodels.api as sm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT, FIG = ROOT / "output", ROOT / "figures"
OUT.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
FUNDS = ["VCX", "DXYZ", "RVI", "RVII"]
LABS = ["Anthropic", "OpenAI", "SpaceX"]
SPACEX_IPO, ANT_IPO = pd.Timestamp("2026-06-12"), pd.Timestamp("2026-11-19")
SPCX_SHARES_BN = 13.08          # Reuters share count at IPO (data/spacex_ipo.md)
COL = {"VCX": "#257de0", "DXYZ": "#f47230", "RVI": "#00b894", "RVII": "#f2a600", "XOVR": "#ee7fac"}
LAB_COL = {"Anthropic": "#257de0", "OpenAI": "#00b894", "SpaceX": "#f47230"}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6})
R = []                            # lines of output/results.md


def say(s=""):
    print(s); R.append(s)


# ----------------------------------------------------------------------------- data
px = pd.read_csv(ROOT / "data/prices.csv", parse_dates=["date"])
P = px.pivot(index="date", columns="ticker", values="close").sort_index()
us_days = P["SPY"].dropna().index
P = P.reindex(us_days)
perp = pd.read_csv(ROOT / "data/perps_daily.csv", parse_dates=["date"])
Q = perp.pivot(index="date", columns="coin", values="close").sort_index()
Q_raw = Q.copy()
# SpaceX acquired xAI on 2026-02-02 (all stock): SpaceX holders' stake = 1000/1250 of the combined company. The perp
# switched to the combined company on 2026-02-03. Put pre-merger SpaceX values in combined-company units (x1.25) so
# that ratios across the merger equal the return to a SpaceX holder.
MERGER_X = 1250.0 / 1000.0
Q.loc[Q.index < "2026-02-03", "vntl:SPACEX"] *= MERGER_X
nav = pd.read_csv(ROOT / "data/nav_obs.csv", parse_dates=["asof", "published"]).rename(columns={"asof": "qdate"})
hold = pd.read_csv(ROOT / "data/holdings.csv", parse_dates=["asof"]).rename(columns={"asof": "qdate"})
hold["w"] = hold.weight_pct / 100
rounds = pd.read_csv(ROOT / "data/private_rounds.csv", parse_dates=["date_announced"])

# perp-implied valuation, $bn, on US trading days (perp daily close = 00:00 UTC, i.e. ~19:00-20:00 ET)
cal = pd.date_range("2025-11-01", us_days.max())
Qc = Q.reindex(cal)
V_perp = pd.DataFrame(index=cal)
V_perp["Anthropic"] = Qc["vntl:ANTHROPIC"].where(cal <= "2026-06-15").combine_first(
    Qc["io:ANTH"].where(cal >= "2026-08-19"))
V_perp["OpenAI"] = Qc["vntl:OPENAI"].where(cal <= "2026-06-15").combine_first(
    Qc["io:OAI"].where(cal >= "2026-09-02"))
spcx = P["SPCX"].reindex(cal).ffill() * SPCX_SHARES_BN
V_perp["SpaceX"] = Qc["vntl:SPACEX"].where(cal < SPACEX_IPO).combine_first(spcx.where(cal >= SPACEX_IPO))
V_perp = V_perp.reindex(us_days)

# last-round valuation step function ($bn): rounds, tenders, IPO prices; not "talks"; Anthropic tender was pre-money
rr = rounds[rounds.company.isin(LABS) & rounds.event_type.isin(["round", "tender", "IPO"])]
rr = rr[~((rr.company == "Anthropic") & (rr.event_type == "tender"))].dropna(subset=["post_money_usd_bn"])
V_round = pd.DataFrame(index=pd.date_range("2025-01-01", us_days.max()))
for c in LABS:
    s = rr[rr.company == c].sort_values("date_announced").set_index("date_announced").post_money_usd_bn
    s = s[~s.index.duplicated(keep="last")]
    V_round[c] = s.reindex(V_round.index).ffill()
# SpaceX acquired xAI on 2026-02-02 (all stock, ~$1.25T combined). Fund weights, the perp and the 13.08bn IPO share
# count all refer to the combined company, so the pre-IPO mark is the combined $1,250bn, not SpaceX's own $1,000bn.
V_round.loc[(V_round.index >= "2026-02-02") & (V_round.index < SPACEX_IPO), "SpaceX"] = 1250.0
V_round.loc[V_round.index < "2026-02-02", "SpaceX"] *= MERGER_X      # pre-merger rounds in combined units
# after listing, a listed lab's "round" value is its market value
V_round.loc[V_round.index >= SPACEX_IPO, "SpaceX"] = spcx.reindex(V_round.index).ffill()
V_round_us = V_round.reindex(us_days)
# perp where it trades; across the Jun-Aug gap carry the last perp value; before any perp, the last round
V_perp_f = V_perp.ffill().combine_first(V_round_us)
# Manager marks. Default: the lab is marked at its last round at the quarter end. Where a fund's filings show the
# position's dollar value, back the mark out instead. VCX Anthropic: $112.0M at 3/31 (16.5% of $678.9M) at the $380bn
# round; $174.0M at 6/30 (22.4% of $777.0M) and about the same at 9/30 (vehicles unchanged, per the N-CSRS), i.e.
# ~$590bn if no Anthropic was bought in Q2, not the $965bn Series H. Set MARK_MODE=round to use rounds only.
# Lower variant: the SaxeCap VIII vehicle alone went $112.4M -> $128.2M (+14%), i.e. 380 x 1.14 = $433bn, if the
# AI Access 12 position was a new purchase (VCX_ANTH_MARK=433).
import os
MARK_MODE = os.environ.get("MARK_MODE", "filings")
MARK_OVERRIDE = {("VCX", "2026-06-30", "Anthropic"): 590.0, ("VCX", "2026-09-30", "Anthropic"): 590.0}
if os.environ.get("VCX_ANTH_MARK"):
    for k in list(MARK_OVERRIDE):
        MARK_OVERRIDE[k] = float(os.environ["VCX_ANTH_MARK"])


def mark(fund, qdate):
    b = (V_round.loc[qdate] if qdate >= V_round.index.min() else V_round.iloc[0]).copy()
    if MARK_MODE == "filings":
        for (f_, d_, c_), v_ in MARK_OVERRIDE.items():
            if f_ == fund and pd.Timestamp(d_) == qdate:
                b[c_] = v_
    return b


def asof_row(df, t, col="qdate"):
    d = df[df[col] <= t]
    return d.iloc[-1] if len(d) else df.iloc[0]


def weights(fund, t):
    h = hold[(hold.fund == fund) & (hold.qdate <= t)]
    if h.empty:
        h = hold[hold.fund == fund]
        h = h[h.qdate == h.qdate.min()]
    else:
        h = h[h.qdate == h.qdate.max()]
    return {c: float(h[h.company == c].w.sum()) for c in LABS}


# ----------------------------------------------------------------------------- look-through NAV panel
rows = []
SAMPLE_START = {"DXYZ": pd.Timestamp("2025-06-30")}   # DXYZ listed 2024; this pilot starts mid-2025
for f in FUNDS:
    nf = nav[nav.fund == f].sort_values("qdate").reset_index(drop=True)
    for t in P[f].dropna().index:
        if t < SAMPLE_START.get(f, t) or t < nf.qdate.min():
            continue
        pub = nf[nf.published <= t]
        if pub.empty:                                         # no NAV public yet: do not borrow one from the future
            continue
        q = pub.iloc[-1]                                      # main: latest NAV public on t (real time)
        qa = asof_row(nf, t)                                  # robustness: latest NAV with as-of date <= t, even if not yet public
        nav_pub = q.nav_ps
        w = weights(f, q.qdate)
        base = mark(f, q.qdate)
        adj_r = sum(w[c] * (V_round_us.loc[t, c] / base[c] - 1) for c in LABS if w[c] > 0)
        adj_p = sum(w[c] * (V_perp_f.loc[t, c] / base[c] - 1) for c in LABS if w[c] > 0)
        price = P.loc[t, f]
        lt_round, lt_perp = q.nav_ps * (1 + adj_r), q.nav_ps * (1 + adj_p)
        rec = dict(fund=f, date=t, price=price, nav_asof=q.nav_ps, nav_asof_date=q.qdate, nav_published=nav_pub,
                   nav_expost=qa.nav_ps, nav_expost_date=qa.qdate,
                   prem_reported=price / nav_pub - 1, prem_expost=price / qa.nav_ps - 1,
                   lt_nav_round=lt_round, lt_nav_perp=lt_perp,
                   prem_adj_round=price / lt_round - 1, prem_adj_perp=price / lt_perp - 1,
                   **{f"w_{c}": w[c] for c in LABS})
        # Anthropic valuation that sets the price equal to look-through NAV (others marked to perp).
        # Main: latest public NAV, with weights and round marks at its as-of date.
        # Ex post: latest NAV with as-of date <= t (the manager's own later-published valuation).
        if w["Anthropic"] > 0:
            oth = sum(w[c] * (V_perp_f.loc[t, c] / base[c] - 1) for c in ["OpenAI", "SpaceX"] if w[c] > 0)
            rec["implied_anthropic_bn"] = base["Anthropic"] * (1 + (price / q.nav_ps - 1 - oth) / w["Anthropic"])
            rec["other_adj"] = oth
            if f == "VCX":   # Anthropic-mark variants (only the Anthropic base changes)
                for lab_, b_ in [("roundmark", V_round.loc[q.qdate, "Anthropic"]),
                                 ("mark433", 433.0 if (f, str(q.qdate.date()), "Anthropic") in MARK_OVERRIDE else base["Anthropic"])]:
                    rec[f"implied_anthropic_{lab_}_bn"] = b_ * (1 + (price / q.nav_ps - 1 - oth) / w["Anthropic"])
            rec["anthropic_perp_bn"] = V_perp.loc[t, "Anthropic"]
            rec["anthropic_round_bn"] = V_round_us.loc[t, "Anthropic"]
            rec["anthropic_mark_bn"] = base["Anthropic"]
        wa = weights(f, qa.qdate)
        if wa["Anthropic"] > 0:
            ba = mark(f, qa.qdate)
            otha = sum(wa[c] * (V_perp_f.loc[t, c] / ba[c] - 1) for c in ["OpenAI", "SpaceX"] if wa[c] > 0)
            rec["implied_anthropic_expost_bn"] = ba["Anthropic"] * (1 + (price / qa.nav_ps - 1 - otha) / wa["Anthropic"])
        rows.append(rec)
panel = pd.DataFrame(rows)
panel.to_csv(OUT / "premium_panel.csv", index=False)

say("# Results: what public markets pay for private AI (pilot, run " + pd.Timestamp.today().strftime("%Y-%m-%d") + ")")
say()
say("## Data coverage")
cov = panel.groupby("fund").agg(first=("date", "min"), last=("date", "max"), fund_days=("date", "count"))
cov["nav_obs"] = nav.groupby("fund").size()
say(cov.to_markdown())
pc = V_perp.notna().sum()
say(f"\nPerp-valuation days on US trading days: Anthropic {pc['Anthropic']}, OpenAI {pc['OpenAI']}, "
    f"SpaceX {pc['SpaceX']} (SpaceX after 2026-06-12 = SPCX close x {SPCX_SHARES_BN}bn shares). "
    "Gaps: Anthropic and OpenAI perps stop 2026-06-15 (Ventuals shut down) and restart 2026-08-19 / 2026-09-02 (EntropyIO).")
say("NAV is quarterly for every fund (no fund publishes a daily NAV), published 6 to 60 days after quarter end.")

# peak premia
say("\n## Premium levels")
pk = panel.loc[panel.groupby("fund").prem_reported.idxmax(), ["fund", "date", "price", "nav_published", "prem_reported", "prem_adj_perp"]]
say("Highest closing premium on the reported NAV, and the same day's premium on the perp look-through NAV:")
say(pk.round(3).to_markdown(index=False))
last = panel.groupby("fund").tail(1)[["fund", "date", "price", "nav_published", "prem_reported", "prem_adj_round", "prem_adj_perp"]]
say("\nLatest day:")
say(last.round(3).to_markdown(index=False))
v = panel[panel.fund == "VCX"].dropna(subset=["implied_anthropic_bn"])
vi = v.loc[v.implied_anthropic_bn.idxmax()]
say(f"\nVCX-implied Anthropic value (sets VCX price = look-through NAV, OpenAI/SpaceX at perp): peak "
    f"${vi.implied_anthropic_bn/1000:.1f}T on {vi.date.date()} (perp ${vi.anthropic_perp_bn:.0f}bn, last round "
    f"${vi.anthropic_round_bn:.0f}bn, fund mark basis ${vi.anthropic_mark_bn:.0f}bn).")
for d in ["2026-03-19", "2026-04-22", "2026-06-11", "2026-09-08", "2026-11-18", "2026-12-03"]:
    r = v[v.date == d]
    if len(r):
        r = r.iloc[0]
        say(f"- {d}: implied ${r.implied_anthropic_bn:,.0f}bn vs perp ${r.anthropic_perp_bn:,.0f}bn vs last round ${r.anthropic_round_bn:,.0f}bn")
pre = v[v.date < SPACEX_IPO]
say(f"Median before the SpaceX IPO ({len(pre)} days): implied ${pre.implied_anthropic_bn.median():,.0f}bn vs perp "
    f"${pre.anthropic_perp_bn.median():,.0f}bn. Days with implied value <= 0 (VCX below the value of its other holdings): "
    f"{(v.implied_anthropic_bn <= 0).sum()}, first {v[v.implied_anthropic_bn <= 0].date.min().date()}.")
rr_ = (v.implied_anthropic_bn / v.anthropic_perp_bn).groupby(v.date.dt.to_period("M")).median()
say("Monthly median of implied / perp: " + ", ".join(f"{k}: {x:.2f}" for k, x in rr_.dropna().items()))
def _below_from(col):
    a = v[v.date > "2026-08-01"]; r = a[col] / a.anthropic_perp_bn
    return a[r >= 1].date.max() + pd.offsets.BDay(1) if (r >= 1).any() else a.date.min()
for col, lab_ in [("implied_anthropic_bn", "filed mark (main)"), ("implied_anthropic_roundmark_bn", "round mark ($965bn)"),
                  ("implied_anthropic_mark433_bn", "$433bn mark")]:
    mm = (v[col] / v.anthropic_perp_bn).groupby(v.date.dt.to_period("M")).median()
    say(f"VCX Anthropic mark variant, {lab_}: Sep median implied/perp {mm.get(pd.Period('2026-09'), float('nan')):.2f}, "
        f"Nov {mm.get(pd.Period('2026-11'), float('nan')):.2f}; implied stays below the perp from {_below_from(col).date()}.")
say(f"Ex-post version (latest quarter-end NAV even if not yet published): peak "
    f"${v.implied_anthropic_expost_bn.max()/1000:.1f}T on {v.loc[v.implied_anthropic_expost_bn.idxmax()].date.date()}; median before the "
    f"SpaceX IPO ${pre.implied_anthropic_expost_bn.median():,.0f}bn.")
# sensitivity of the peak-day number to the inputs it rests on
r0 = vi
nav0, w0, b0, oth0 = r0.nav_asof, r0.w_Anthropic, r0.anthropic_mark_bn, r0.other_adj
def imp(nav_=nav0, w_=w0, b_=b0):
    return b_ * (1 + (r0.price / nav_ - 1 - oth0) / w_)
say(f"Sensitivity of the {r0.date.date()} value (base: NAV ${nav0:.2f}, Anthropic weight {w0:.1%}, mark ${b0:.0f}bn): "
    f"weight 22.4% (VCX's highest) -> ${imp(w_=0.224)/1000:.1f}T; mark at a 22.1% discount (${0.779*b0:.0f}bn) -> ${imp(b_=0.779*b0)/1000:.1f}T; "
    f"NAV $18.97 (31 Mar, published 1 Jun) -> ${imp(nav_=18.97)/1000:.1f}T (other labs held fixed).")
say(f"More sensitivity: Anthropic marked at the same share of the round as VCX's Q2 mark (590/965 x ${b0:.0f}bn = "
    f"${590/965*b0:.0f}bn) -> ${imp(b_=590/965*b0)/1000:.1f}T; weight 22.4% and a 22.1% discount together -> "
    f"${imp(w_=0.224, b_=0.779*b0)/1000:.1f}T; perp that day ${r0.anthropic_perp_bn:.0f}bn. Day before / after: "
    + ", ".join(f"{d.date()} ${x/1000:.1f}T ({x/pp:.0f}x perp)" for d, x, pp in
                v[(v.date >= r0.date - pd.Timedelta(days=4)) & (v.date <= r0.date + pd.Timedelta(days=4))][["date", "implied_anthropic_bn", "anthropic_perp_bn"]].values))
say(f"Spreading the premium over all of VCX instead: the price was {r0.price/r0.lt_nav_perp:.1f}x the perp look-through NAV on that day, "
    f"so every holding would have to be worth {r0.price/r0.lt_nav_perp:.1f}x its mark.")
panel[panel.fund == "VCX"][["date", "price", "nav_asof", "nav_published", "implied_anthropic_bn", "implied_anthropic_expost_bn",
                            "anthropic_perp_bn", "anthropic_round_bn"]].to_csv(
    OUT / "vcx_implied_anthropic.csv", index=False)

# ----------------------------------------------------------------------------- K1: IPO windows
say("\n## K1: premia around the SpaceX IPO (2026-06-12) and the Anthropic IPO (2026-11-19)")
say("Premium measured against the fixed pre-event quarter-end NAV, so the change is a price change. "
    "'adj' = premium on the perp look-through NAV. Windows: mean over trading days [-k,-1] vs [0,k-1]. "
    "Relative return = log(P_f/P_QQQ) from day -1 to day k-1.")


def window_stats(f, ev, k, series=None):
    s = P[f].dropna() if series is None else series
    idx = s.index
    if ev not in idx or idx.get_loc(ev) < k or idx.get_loc(ev) + k > len(idx):
        if ev not in idx or idx.get_loc(ev) < k:
            return None
    i = idx.get_loc(ev)
    pre, post = idx[i - k:i], idx[i:min(i + k, len(idx))]
    return pre, post


k1 = []
for ev, k, lab in [(SPACEX_IPO, 20, "SpaceX"), (SPACEX_IPO, 10, "SpaceX"), (ANT_IPO, 10, "Anthropic")]:
    for f in FUNDS + ["XOVR"]:
        s = P[f].dropna()
        ws = window_stats(f, ev, k)
        if ws is None:
            continue
        pre, post = ws
        rel = np.log(P.loc[post[-1], f] / P.loc[pre[-1], f]) - np.log(P.loc[post[-1], "QQQ"] / P.loc[pre[-1], "QQQ"])
        rec = dict(event=f"{lab} IPO", k=k, fund=f, n_post=len(post), rel_logret=rel)
        if f in FUNDS:
            pf = panel[panel.fund == f].set_index("date")
            nav0 = pf.loc[pre[-1], "nav_asof"]; lt0 = pf.loc[pre[-1]]
            # look-through NAV re-based to the pre-event quarter
            prem = pf.price / nav0 - 1
            w = weights(f, ev - pd.Timedelta(days=1))
            qd = pf.loc[pre[-1], "nav_asof_date"]
            base = mark(f, qd)
            ltp = nav0 * (1 + sum((w[c] * (V_perp_f[c] / base[c] - 1) for c in LABS if w[c] > 0), 0 * V_perp_f["SpaceX"]))
            padj = pf.price / ltp.reindex(pf.index) - 1
            rec.update(w_lab=w[lab], prem_pre=prem.loc[pre].mean(), prem_post=prem.loc[post].mean(),
                       adj_pre=padj.loc[pre].mean(), adj_post=padj.loc[post].mean())
            rec["d_prem"] = rec["prem_post"] - rec["prem_pre"]; rec["d_adj"] = rec["adj_post"] - rec["adj_pre"]
        k1.append(rec)
k1 = pd.DataFrame(k1)
k1.to_csv(OUT / "k1_ipo_windows.csv", index=False)
say(k1.round(3).to_markdown(index=False))
for f in ["VCX", "DXYZ", "RVI"]:
    s_ = P[f].dropna(); m_ = s_["2026-04-15":"2026-06-11"]
    say(f"{f}: pre-IPO peak close {m_.max():.2f} on {m_.idxmax().date()}; close 2026-06-11 {s_['2026-06-11']:.2f} "
        f"({s_['2026-06-11']/m_.max()-1:+.1%} from peak); close 2026-06-12 {s_['2026-06-12']:.2f} ({s_['2026-06-12']/s_['2026-06-11']-1:+.1%} on IPO day)")
say("XOVR is an ETF (creations keep it at NAV); it has no NAV series here, so only its relative return is shown.")

# ----------------------------------------------------------------------------- returns for K2
lr = np.log(P).diff()
Vr = np.log(V_perp).diff()       # NaN across perp gaps (first day after a gap) by construction


def hreturn(f, t):
    w = weights(f, t)
    if all(w[c] == 0 for c in LABS):
        return 0.0
    vals = [w[c] * Vr.loc[t, c] for c in LABS if w[c] > 0]
    return np.nan if any(pd.isna(vals)) else float(np.sum(vals))


def build(freq):
    if freq == "W":
        Pw = P.resample("W-FRI").last(); Vw = V_perp.resample("W-FRI").last()
        L = np.log(Pw).diff(); VR = np.log(Vw).diff()
        # drop weeks spanning a perp gap
        gap = V_perp.isna().resample("W-FRI").sum()
        for c in LABS:
            VR.loc[gap[c] > 0, c] = np.nan
    else:
        L, VR = lr, Vr
    out = []
    for f in FUNDS:
        for t in L[f].dropna().index:
            w = weights(f, t)
            vals = {c: VR.loc[t, c] if t in VR.index else np.nan for c in LABS}
            h = sum(w[c] * vals[c] for c in LABS if w[c] > 0) if any(w[c] > 0 for c in LABS) else 0.0
            out.append(dict(fund=f, date=t, r=L.loc[t, f], qqq=L.loc[t, "QQQ"], spy=L.loc[t, "SPY"], h=h,
                            **{f"r_{c}": vals[c] for c in LABS}, **{f"w_{c}": w[c] for c in LABS}))
    d = pd.DataFrame(out)
    d["h_lag"] = d.groupby("fund").h.shift(1)
    return d


def ols(y, X, lags):
    m = sm.OLS(y, sm.add_constant(X), missing="drop").fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return m


say("\n## K2: does the fund price track its holdings' value?")
say("h = sum over labs of (holding weight x perp log return). If price follows look-through value at a stable premium, "
    "the beta on h is 1. Controls: QQQ. HAC standard errors. Daily model adds h(t-1) because perps close at ~20:00 ET.")
k2 = []
panels = {}
for freq in ["D", "W"]:
    d = build(freq); panels[freq] = d
    for f in ["VCX", "DXYZ", "RVI"]:
        x = d[(d.fund == f)].dropna(subset=["r", "h", "qqq"])
        x = x[x[[f"w_{c}" for c in LABS]].sum(axis=1) > 0]
        cols = ["h", "h_lag", "qqq"] if freq == "D" else ["h", "qqq"]
        x = x.dropna(subset=cols)
        if len(x) < 8:
            continue
        m = ols(x.r, x[cols], 5 if freq == "D" else 2)
        b = m.params["h"] + (m.params["h_lag"] if freq == "D" else 0)
        if freq == "D":
            cv = m.cov_params(); se = np.sqrt(cv.loc["h", "h"] + cv.loc["h_lag", "h_lag"] + 2 * cv.loc["h", "h_lag"])
        else:
            se = m.bse["h"]
        k2.append(dict(freq=freq, fund=f, n=int(m.nobs), beta_h=b, se=se, t_vs0=b / se, t_vs1=(b - 1) / se,
                       beta_qqq=m.params["qqq"], r2=m.rsquared, mean_w_ai=x[[f"w_{c}" for c in LABS]].sum(axis=1).mean()))
k2 = pd.DataFrame(k2)
k2.to_csv(OUT / "k2_betas.csv", index=False)
say(k2.round(3).to_markdown(index=False))

# lab-by-lab betas vs weights (weekly, DXYZ and VCX)
say("\nLab by lab (weekly; fund return on each perp's return + QQQ). A fundamentals-only price gives beta = weight.")
lb = []
dW = panels["W"]
for f in ["VCX", "DXYZ"]:
    x = dW[dW.fund == f].dropna(subset=["r", "qqq"])
    labs = [c for c in LABS if x[f"w_{c}"].mean() > 0]
    x = x.dropna(subset=[f"r_{c}" for c in labs])
    if len(x) < 8:
        continue
    m = ols(x.r, x[[f"r_{c}" for c in labs] + ["qqq"]], 2)
    for c in labs:
        lb.append(dict(fund=f, lab=c, n=int(m.nobs), beta=m.params[f"r_{c}"], se=m.bse[f"r_{c}"],
                       mean_weight=x[f"w_{c}"].mean()))
lb = pd.DataFrame(lb); lb.to_csv(OUT / "k2_lab_betas.csv", index=False)
say(lb.round(3).to_markdown(index=False))

# common factor: residual correlations (weekly), incl. RVII which holds no AI lab
say("\nCommon factor: weekly residuals after removing h and QQQ (RVII: QQQ only).")
res = {}
for f in FUNDS:
    x = dW[dW.fund == f].dropna(subset=["r", "qqq", "h"]).set_index("date")
    m = sm.OLS(x.r, sm.add_constant(x[["h", "qqq"]] if x.h.abs().sum() > 0 else x[["qqq"]])).fit()
    res[f] = m.resid
res = pd.DataFrame(res)
cc = res.corr(min_periods=8); nn = res.notna().astype(int).T @ res.notna().astype(int)
say(cc.round(2).to_markdown()); say("\nOverlapping weeks:"); say(nn.to_markdown())
cc.to_csv(OUT / "k2_resid_corr.csv")
x = res[["VCX", "DXYZ"]].dropna()
m = sm.OLS(x.VCX, sm.add_constant(x.DXYZ)).fit(cov_type="HAC", cov_kwds={"maxlags": 2})
say(f"\nVCX residual on DXYZ residual: beta {m.params['DXYZ']:.2f} (t {m.tvalues['DXYZ']:.2f}), n = {int(m.nobs)} weeks.")
x = res[["RVII", "RVI"]].dropna()
if len(x) >= 6:
    m2 = sm.OLS(x.RVII, sm.add_constant(x.RVI)).fit()
    say(f"RVII (no AI labs) residual on RVI residual: beta {m2.params['RVI']:.2f} (t {m2.tvalues['RVI']:.2f}), n = {int(m2.nobs)} weeks.")

# ----------------------------------------------------------------------------- K3: re-mark news
say("\n## K3: does the price move when the private value moves, or when the NAV is published?")
say("AR = fund log return minus QQQ log return, summed over trading days [0,+1]. 'Implied NAV move' = "
    "weight x (new round / old round - 1) for round events, or the published NAV change.")
ev = []
for f in ["VCX", "DXYZ", "RVI"]:
    nf = nav[nav.fund == f].sort_values("qdate").reset_index(drop=True)
    for i in range(1, len(nf)):
        if "IPO" in str(nf.source[i - 1])[:8]:        # previous NAV is an IPO value: the change is fees, not a re-mark
            continue
        # expected NAV from public information: previous NAV re-marked to the last public rounds at the new quarter end
        w0 = weights(f, nf.qdate[i - 1]); b0 = V_round.loc[nf.qdate[i - 1]]; b1 = V_round.loc[nf.qdate[i]]
        exp_nav = nf.nav_ps[i - 1] * (1 + sum(w0[c] * (b1[c] / b0[c] - 1) for c in LABS if w0[c] > 0 and b0[c] == b0[c]))
        ev.append(dict(fund=f, type="NAV published", date=nf.published[i],
                       what=f"NAV {nf.qdate[i].date()} {nf.nav_ps[i-1]:.2f}->{nf.nav_ps[i]:.2f}",
                       implied_nav_move=nf.nav_ps[i] / nf.nav_ps[i - 1] - 1, nav_surprise=nf.nav_ps[i] / exp_nav - 1))
    for c in LABS:
        s = rr[rr.company == c].sort_values("date_announced").reset_index(drop=True)
        for i in range(1, len(s)):
            t = s.date_announced[i]
            w = weights(f, t)[c]
            if w > 0 and t >= P[f].dropna().index.min() and s.event_type[i] != "IPO":
                ev.append(dict(fund=f, type=f"{c} {s.event_type[i]}", date=t,
                               what=f"{c} ${s.post_money_usd_bn[i-1]:.0f}bn->${s.post_money_usd_bn[i]:.0f}bn",
                               implied_nav_move=w * (s.post_money_usd_bn[i] / s.post_money_usd_bn[i - 1] - 1)))
ev = pd.DataFrame(ev)
ar = lr.sub(lr["QQQ"], axis=0)
out = []
for _, e in ev.iterrows():
    idx = P[e.fund].dropna().index
    if e.date > idx.max():
        continue
    i = idx.searchsorted(e.date)
    if i + 1 >= len(idx) or i < 5:
        continue
    out.append({**e.to_dict(), "day0": idx[i].date(), "AR_0_1": ar.loc[idx[i:i + 2], e.fund].sum(),
                "AR_m5_m1": ar.loc[idx[i - 5:i], e.fund].sum()})
k3 = pd.DataFrame(out).sort_values(["fund", "date"])
# Variant: date each round at the first press report of talks at about the final valuation (data/private_rounds.csv)
FIRST_REPORT = {("Anthropic", "2026-05-28"): "2026-04-29", ("SpaceX", "2025-12-13"): "2025-12-05",
                ("OpenAI", "2026-11-06"): "2026-10-22"}
alt = []
for _, e in k3[k3.type != "NAV published"].iterrows():
    lab = e.type.split()[0]
    d = pd.Timestamp(FIRST_REPORT.get((lab, str(pd.Timestamp(e.date).date())), e.date))
    idx = P[e.fund].dropna().index; i = idx.searchsorted(d)
    alt.append(dict(fund=e.fund, event=e.what, date_used=d.date(), AR_0_1=ar.loc[idx[i:i + 2], e.fund].sum(),
                    implied_nav_move=e.implied_nav_move))
alt = pd.DataFrame(alt); alt.to_csv(OUT / "k3_rounds_first_report.csv", index=False)
sd_ar = {f: ar[f].dropna().rolling(2).sum().std() for f in ["VCX", "DXYZ", "RVI"]}
k3["z"] = k3.apply(lambda r: r.AR_0_1 / sd_ar[r.fund], axis=1)
k3.to_csv(OUT / "k3_events.csv", index=False)
say(k3.drop(columns=["date"]).round(3).to_markdown(index=False))
# inference: t-interval for the mean AR, its gap to the one-for-one benchmark, and a random-day comparison
ar2 = {f: ar[f].dropna().rolling(2).sum().shift(-1).dropna() for f in ["VCX", "DXYZ", "RVI"]}   # AR over [t, t+1]
rng = np.random.default_rng(7)
k3s = []
for typ in ["NAV published", "round or tender"]:
    s = k3[k3.type == "NAV published"] if typ == "NAV published" else k3[k3.type != "NAV published"]
    n = len(s); m = s.AR_0_1.mean(); se = s.AR_0_1.std(ddof=1) / np.sqrt(n); tc = stats.t.ppf(0.975, n - 1)
    g = s.AR_0_1 - s.implied_nav_move; mg = g.mean(); seg = g.std(ddof=1) / np.sqrt(n)
    # random-day benchmark: same funds, same number of events per fund, 20,000 draws of random days
    draws = sum(rng.choice(ar2[f].values, size=(20000, c)).sum(axis=1) for f, c in s.fund.value_counts().items()) / n
    k3s.append(dict(events=typ, n=n, mean_nav_move=s.implied_nav_move.mean(), mean_AR=m, ci_lo=m - tc * se, ci_hi=m + tc * se,
                    gap_vs_one_for_one=mg, gap_ci_lo=mg - tc * seg, gap_ci_hi=mg + tc * seg,
                    random_day_pct=(draws < m).mean(), n_positive=int((s.AR_0_1 > 0).sum())))
    for f, sf in s.groupby("fund"):
        k3s.append(dict(events=f"{typ}: {f}", n=len(sf), mean_nav_move=sf.implied_nav_move.mean(), mean_AR=sf.AR_0_1.mean(),
                        n_positive=int((sf.AR_0_1 > 0).sum())))
k3s = pd.DataFrame(k3s); k3s.to_csv(OUT / "k3_summary.csv", index=False)
say("\nK3 summary: mean AR[0,1] with 95% t-interval; gap = AR minus the NAV move (0 if price moves one for one); "
    "random_day_pct = share of random-day draws (same funds, same counts) with a lower mean AR.")
say(k3s.round(3).to_markdown(index=False))
say(f"\nRound events dated at the first press report of talks (3 rounds; 6 of 10 fund-events move): mean AR[0,1] {alt.AR_0_1.mean():+.3f}, "
    f"corr(AR, implied move) {alt[['AR_0_1', 'implied_nav_move']].corr().iloc[0, 1]:.2f}.")
wins = []
for lo, hi in [(0, 0), (0, 1), (0, 2), (-1, 1)]:
    for typ, sub in [("NAV published", k3[k3.type == "NAV published"]), ("round or tender", k3[k3.type != "NAV published"])]:
        vals = []
        for _, e in sub.iterrows():
            idx = P[e.fund].dropna().index; i = idx.searchsorted(e.date)
            vals.append(ar.loc[idx[i + lo:i + hi + 1], e.fund].sum())
        wins.append(dict(window=f"[{lo},{hi}]", events=typ, mean_AR=np.mean(vals), median_AR=np.median(vals)))
say("Window sensitivity:"); say(pd.DataFrame(wins).round(3).to_markdown(index=False))
sn = k3[k3.type == "NAV published"]
ms = sm.OLS(sn.AR_0_1, sm.add_constant(sn.nav_surprise)).fit()
ms3 = sm.OLS(sn.AR_0_1, sm.add_constant(sn.nav_surprise)).fit(cov_type="HC3")
msfe = sm.OLS(sn.AR_0_1, pd.concat([sn.nav_surprise, pd.get_dummies(sn.fund, dtype=float)], axis=1)).fit(cov_type="HC3")
g2 = sn.AR_0_1 - sn.nav_surprise; tc2 = stats.t.ppf(0.975, len(sn) - 1)
say(f"\nNAV surprise (published NAV vs previous NAV re-marked to public rounds at the new quarter end): mean "
    f"{sn.nav_surprise.mean():+.3f}; AR minus surprise {g2.mean():+.3f} (95% CI {g2.mean() - tc2 * g2.std(ddof=1) / np.sqrt(len(sn)):+.3f} "
    f"to {g2.mean() + tc2 * g2.std(ddof=1) / np.sqrt(len(sn)):+.3f}); slope of AR on surprise {ms.params.iloc[1]:.2f} "
    f"(OLS se {ms.bse.iloc[1]:.2f}; HC3 se {ms3.bse.iloc[1]:.2f}, 95% CI {ms3.conf_int().iloc[1, 0]:+.2f} to {ms3.conf_int().iloc[1, 1]:+.2f}; n = {len(sn)}). With fund fixed effects: "
    f"{msfe.params['nav_surprise']:.2f} (HC3 se {msfe.bse['nav_surprise']:.2f}).")
# did rounds price below the perp the day before?
rp = []
for lab_, coin, d_ in [("Anthropic", "vntl:ANTHROPIC", "2026-05-28"), ("SpaceX", "vntl:SPACEX", "2025-12-13"),
                       ("SpaceX", "vntl:SPACEX", "2026-02-02"), ("OpenAI", "vntl:OPENAI", "2026-03-31"), ("OpenAI", "io:OAI", "2026-11-06")]:
    pr = Q_raw[coin].dropna()[:pd.Timestamp(d_) - pd.Timedelta(days=1)]
    val = float(rr[(rr.company == lab_) & (rr.date_announced == d_)].post_money_usd_bn.iloc[0])   # SpaceX Feb: standalone $1,000bn
    rp.append(dict(lab=lab_, date=d_, round_bn=val, perp_day_before=pr.iloc[-1], diff=val / pr.iloc[-1] - 1))
rp = pd.DataFrame(rp); rp.to_csv(OUT / "k3_rounds_vs_perp.csv", index=False)
say("Rounds against the perp close the day before (raw perp and round values; SpaceX Feb = standalone $1,000bn vs the pre-merger perp):")
say(rp.round(3).to_markdown(index=False))
for typ in ["NAV published", "round or tender"]:
    s = k3[k3.type == "NAV published"] if typ == "NAV published" else k3[k3.type != "NAV published"]
    if len(s):
        say(f"\n{typ}: n = {len(s)}, mean AR[0,1] = {s.AR_0_1.mean():.3f}, mean implied NAV move = {s.implied_nav_move.mean():.3f}, "
            f"corr(AR, implied move) = {s[['AR_0_1','implied_nav_move']].corr().iloc[0,1]:.2f}")

# ----------------------------------------------------------------------------- K4: placebos
say("\n## K4: placebo dates and placebo funds")
say("Statistic: relative log return vs QQQ from day -1 to day +19 (k = 20) around each date. "
    "Placebo distribution = the same statistic on every other trading date in the fund's sample with a full window.")
k4 = []
for f in ["VCX", "DXYZ", "RVI", "XOVR", "BIZD", "PDI", "NUV", "ARKK"]:
    s = np.log(P[f] / P["QQQ"]).dropna()
    s_all = s
    s = s[s.index >= "2025-06-01"]
    idx = s.index
    stat = pd.Series({idx[i]: s.iloc[i + 19] - s.iloc[i - 1] for i in range(1, len(idx) - 19)})
    ia = s_all.index
    stat_all = pd.Series({ia[i]: s_all.iloc[i + 19] - s_all.iloc[i - 1] for i in range(1, len(ia) - 19)})
    for evd, name in [(SPACEX_IPO, "SpaceX IPO")]:
        if evd not in stat.index:
            continue
        a = stat.loc[evd]
        plac = stat.drop(stat.index[abs((stat.index - evd).days) <= 30])
        k4.append(dict(fund=f, event=name, stat=a, placebo_mean=plac.mean(), placebo_sd=plac.std(),
                       pct_rank=(plac < a).mean(), n_placebo=len(plac),
                       pct_rank_full_history=(stat_all.drop(stat_all.index[abs((stat_all.index - evd).days) <= 30]) < a).mean(),
                       n_placebo_full=len(stat_all) - int((abs((stat_all.index - evd).days) <= 30).sum())))
k4 = pd.DataFrame(k4); k4.to_csv(OUT / "k4_placebo.csv", index=False)
say(k4.round(3).to_markdown(index=False))
# Anthropic IPO: only 10 post days, use k = 10
say("\nAnthropic IPO with k = 10 (day -1 to +9):")
k4b = []
for f in ["VCX", "DXYZ", "RVI", "RVII", "XOVR", "BIZD", "PDI"]:
    s = np.log(P[f] / P["QQQ"]).dropna(); s = s[s.index >= "2025-06-01"]; idx = s.index
    stat = pd.Series({idx[i]: s.iloc[i + 9] - s.iloc[i - 1] for i in range(1, len(idx) - 9)})
    if ANT_IPO not in stat.index:
        continue
    a = stat.loc[ANT_IPO]; plac = stat.drop(stat.index[abs((stat.index - ANT_IPO).days) <= 20])
    k4b.append(dict(fund=f, stat=a, placebo_sd=plac.std(), z=(a - plac.mean()) / plac.std(), pct_rank=(plac < a).mean(), n_placebo=len(plac)))
k4b = pd.DataFrame(k4b); k4b.to_csv(OUT / "k4_placebo_anthropic.csv", index=False)
say(k4b.round(3).to_markdown(index=False))

# ----------------------------------------------------------------------------- Power
say("\n## Power")


def retrodesign(D, s, alpha=0.05, sims=200000, seed=1):
    z = stats.norm.ppf(1 - alpha / 2); lam = D / s
    power = 1 - stats.norm.cdf(z - lam) + stats.norm.cdf(-z - lam)
    typeS = stats.norm.cdf(-z - lam) / power
    est = D + s * np.random.default_rng(seed).standard_normal(sims)
    sig = np.abs(est) > s * z
    return power, typeS, np.mean(np.abs(est[sig])) / D


npanel = panel.groupby("fund").size().to_dict()
say(f"Fund-days with a price: {npanel}. Perp-days: {dict(pc)}. "
    f"Weekly K2 observations: {k2[k2.freq=='W'].set_index('fund').n.to_dict()}. "
    f"K3 events: {len(k3)} ({(k3.type=='NAV published').sum()} NAV publications, {(k3.type!='NAV published').sum()} round events).")
pw = []
for _, r in k2.iterrows():
    D = 0.5   # assumed sentiment excess beta: prior excess of 1.0 (premium moves one-for-one with value), halved
    p, ts, tm = retrodesign(D, r.se)
    pw.append(dict(test=f"K2 beta-1 ({r.fund}, {r.freq})", se=r.se, MDE=2.8 * r.se, prior=D, power=p, typeS=ts, typeM=tm))
for _, r in k4.iterrows():
    if r.fund in ["VCX", "DXYZ", "RVI"]:
        w = weights(r.fund, SPACEX_IPO - pd.Timedelta(days=1))["SpaceX"]
        pre = k1[(k1.fund == r.fund) & (k1.k == 20) & (k1.event == "SpaceX IPO")].prem_pre
        prem = float(pre.iloc[0]) if len(pre) else np.nan
        # prior: SpaceX's share of the premium disappears; premium share proportional to weight; halved.
        # in log price terms, a premium drop of x is a price drop of log(1 + x/(1+prem))
        D = abs(np.log(1 - 0.5 * w * prem / (1 + prem))) if prem == prem else np.nan
        if D and D == D and D > 0:
            p, ts, tm = retrodesign(D, r.placebo_sd)
        else:
            p = ts = tm = np.nan
        pw.append(dict(test=f"K1 SpaceX IPO 20-day relative return ({r.fund}, w_SpaceX={w:.3f})", se=r.placebo_sd,
                       MDE=2.8 * r.placebo_sd, prior=D, power=p, typeS=ts, typeM=tm))
pw = pd.DataFrame(pw); pw.to_csv(OUT / "power.csv", index=False)
say(pw.round(3).to_markdown(index=False))
say("K1 prior: half of the pre-IPO premium times the SpaceX weight disappears (expressed as a log price change).")

# ----------------------------------------------------------------------------- Figures
evlines = [(SPACEX_IPO, "SpaceX IPO"), (ANT_IPO, "Anthropic IPO")]

fig, ax = plt.subplots(figsize=(10, 5.2))
for f in ["VCX", "DXYZ", "RVI", "RVII"]:
    x = panel[panel.fund == f].set_index("date")
    x = x[x.index >= "2025-09-01"]
    ax.plot(x.index, 1 + x.prem_reported, color=COL[f], lw=2, label=f"{f}: price / reported NAV")
    if x[[f"w_{c}" for c in LABS]].sum(axis=1).max() > 0:
        ax.plot(x.index, 1 + x.prem_adj_perp, color=COL[f], lw=1.2, ls="--", label=f"{f}: price / perp look-through NAV")
ax.set_yscale("log"); ax.axhline(1, color="#555", lw=1)
ax.set_yticks([0.5, 1, 2, 5, 10, 20]); ax.set_yticklabels(["0.5", "1 (NAV)", "2", "5", "10", "20"])
for d, lab in evlines:
    ax.axvline(d, color="#333", lw=1, ls=":"); ax.text(d, 22, " " + lab, fontsize=9, va="top")
ax.set_ylabel("Price / NAV (log scale)")
ax.set_title("Price relative to NAV, listed funds holding private AI labs")
ax.legend(fontsize=8, ncol=2, loc="lower left", frameon=False)
fig.text(0.01, 0.01, "NAV is quarterly. Reported NAV = last published value. Look-through NAV marks Anthropic, OpenAI and SpaceX "
         "to perp prices (Hyperliquid) or SPCX after listing.", fontsize=7.5, color="#555")
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(FIG / "fig1_premia.png", dpi=150); plt.close(fig)

fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=False)
for ax, (evd, lab, other) in zip(axes, [(SPACEX_IPO, "SpaceX IPO, 2026-06-12", "SPCX"), (ANT_IPO, "Anthropic IPO, 2026-11-19", "ANT")]):
    for f in ["VCX", "DXYZ", "RVI", "RVII", "XOVR"]:
        s = P[f].dropna(); idx = s.index
        if evd not in idx:
            continue
        i = idx.get_loc(evd); lo = max(0, i - 20); hi = min(len(idx), i + 20)
        y = s.iloc[lo:hi] / s.iloc[i - 1]; xx = np.arange(lo - i, hi - i)
        ax.plot(xx, 100 * (y - 1), color=COL[f], lw=2, label=f)
    q = P["QQQ"].dropna(); i = q.index.get_loc(evd)
    ax.plot(np.arange(-20, min(20, len(q) - i)), 100 * (q.iloc[i - 20:i + 20] / q.iloc[i - 1] - 1), color="#888", lw=1.2, ls="--", label="QQQ")
    ax.axvline(0, color="#333", lw=1, ls=":"); ax.axhline(0, color="#555", lw=0.8)
    ax.set_title(lab); ax.set_xlabel("Trading days from first trade")
axes[0].set_ylabel("Price change from day -1 (%)"); axes[0].legend(fontsize=8, frameon=False); axes[1].legend(fontsize=8, frameon=False, loc="lower left")
fig.tight_layout(); fig.savefig(FIG / "fig2_ipo_windows.png", dpi=150); plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 4))
k2p = k2.copy(); k2p["lab"] = k2p.fund + " (" + k2p.freq.map({"D": "daily", "W": "weekly"}) + ")"
yy = np.arange(len(k2p))
ax.errorbar(k2p.beta_h, yy, xerr=1.96 * k2p.se, fmt="o", color="#257de0", ms=7, capsize=3, lw=2)
ax.axvline(1, color="#f47230", lw=1.5, ls="--"); ax.text(1, len(k2p) - 0.4, " beta = 1: price tracks holdings", color="#333", fontsize=8)
ax.axvline(0, color="#555", lw=0.8)
ax.set_yticks(yy); ax.set_yticklabels(k2p.lab); ax.set_xlabel("Beta of fund return on holdings-weighted perp return (95% CI)")
ax.set_title("Do fund prices follow their private AI holdings?")
fig.tight_layout(); fig.savefig(FIG / "fig3_k2_betas.png", dpi=150); plt.close(fig)


def fig_implied(path, size, dpi, big=False):
    x = panel[panel.fund == "VCX"].set_index("date")
    fig, ax = plt.subplots(figsize=size)
    ax.plot(x.index, (x.implied_anthropic_bn / 1000).where(x.implied_anthropic_bn > 0), color="#257de0", lw=2.5,
            label="Anthropic value implied by VCX's price (gaps: below zero)")
    ap = V_perp.Anthropic.reindex(x.index)
    ax.plot(x.index, ap / 1000, color="#f47230", lw=2, label="Anthropic perp (Hyperliquid)")
    ax.step(x.index, V_round_us.Anthropic.reindex(x.index) / 1000, where="post", color="#555", lw=1.5, ls="--",
            label="Last funding round / IPO value")
    ax.set_yscale("log"); ax.set_yticks([0.3, 1, 3, 10, 30, 100]); ax.set_yticklabels(["$0.3T", "$1T", "$3T", "$10T", "$30T", "$100T"])
    ax.axvline(ANT_IPO, color="#333", lw=1, ls=":"); ax.text(ANT_IPO, 0.35, "Anthropic IPO ", ha="right", fontsize=9 if not big else 13)
    ax.set_title("What VCX's share price said Anthropic was worth", fontsize=12 if not big else 20, loc="left")
    ax.legend(frameon=False, fontsize=9 if not big else 14, loc="upper right")
    if big:
        ax.tick_params(labelsize=13)
    fig.text(0.01, 0.01, "Value of Anthropic that makes VCX's price equal its look-through NAV (other holdings at reported NAV, "
             "OpenAI and SpaceX at perp prices). Data: Yahoo, Hyperliquid, fund filings.", fontsize=7.5 if not big else 11, color="#555")
    fig.tight_layout(rect=(0, 0.04, 1, 1)); fig.savefig(path, dpi=dpi); plt.close(fig)


fig_implied(FIG / "fig4_implied_anthropic.png", (10, 5), 150)
fig_implied(FIG / "x_image.png", (16, 9), 100, big=True)

(OUT / "results.md").write_text("\n".join(R) + "\n")
print("\nwrote output/results.md and figures/")
