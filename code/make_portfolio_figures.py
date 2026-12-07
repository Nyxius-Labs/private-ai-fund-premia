"""Portfolio figures for the private-AI-premia write-up. Reads only local outputs; no network.

Run after analysis.py. Figure 4 reads data/uk_trusts_spacex.csv (rebuilt from ../trust_ipo_reveal if that folder exists):
    python3 code/make_portfolio_figures.py
Writes figures/portfolio/*.png and prints the numbers each chart labels, so they can be checked against output/.
"""
import pathlib, sys
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
FIG = ROOT / "figures/portfolio"
FIG.mkdir(parents=True, exist_ok=True)
TRUST = ROOT.parent / "trust_ipo_reveal"

ACCENT, GRAY, LIGHT, INK, INK2 = "#257de0", "#9a9a9a", "#d9d9d9", "#191919", "#666666"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 13, "axes.edgecolor": LIGHT, "axes.linewidth": 1,
    "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2, "xtick.labelsize": 12, "ytick.labelsize": 12,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "axes.grid.axis": "y",
    "grid.color": "#ececec", "grid.linewidth": 1, "figure.facecolor": "white", "axes.facecolor": "white",
    "savefig.facecolor": "white", "legend.frameon": False,
})
SPACEX_IPO, ANTH_IPO = pd.Timestamp("2026-06-12"), pd.Timestamp("2026-11-19")


def frame(fig, title, subtitle, source, top=0.80, bottom=0.14, tsize=19):
    fig.text(0.04, 0.955, title, fontsize=tsize, fontweight="bold", color=INK, va="top")
    fig.text(0.04, 0.875, subtitle, fontsize=13.5, color=INK2, va="top")
    fig.text(0.04, 0.025, source, fontsize=10.5, color=INK2, va="bottom")
    fig.subplots_adjust(left=0.09, right=0.96, top=top, bottom=bottom)


def month_axis(ax, fmt="%b"):
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter(fmt))


def vline(ax, x, label, y=0.97, ha="left"):
    ax.axvline(x, color=GRAY, lw=1, ls=(0, (3, 3)), zorder=1)
    lab = " " + label if ha == "left" else label + " "
    ax.text(x, y, lab, transform=ax.get_xaxis_transform(), fontsize=11, color=INK2, va="top", ha=ha)


# 1. Headline: VCX-implied Anthropic value vs the perp (1200 x 675)
v = pd.read_csv(OUT / "vcx_implied_anthropic.csv", parse_dates=["date"]).set_index("date")
imp, perp = v.implied_anthropic_bn / 1000, v.anthropic_perp_bn / 1000
pk = imp.idxmax()
print(f"[fig1] implied peak ${imp.max():.1f}T on {pk.date()}, perp that day ${perp[pk]:.2f}T; last {v.index[-1].date()} implied ${imp.iloc[-1]:.2f}T perp ${perp.iloc[-1]:.2f}T")
fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
ax.plot(imp.index, imp, color=ACCENT, lw=2.2, zorder=3)
# break the perp line across its data gap (Ventuals shut 15 Jun, EntropyIO from 19 Aug)
gap = perp.index.to_series().diff().dt.days > 7
pp = perp.copy(); pp[gap] = np.nan
pp = pd.concat([pp, pd.Series(np.nan, index=perp.index[gap] - pd.Timedelta(days=1))]).sort_index()
ax.plot(pp.index, pp, color=INK, lw=1.8, zorder=3)
ax.axhline(0, color=GRAY, lw=1)
ax.annotate(f"${imp.max():.1f}T on {pk.day} {pk:%b}\n(perp that day: ${perp[pk]:.1f}T)", (pk, imp.max()), xytext=(12, -2), textcoords="offset points",
            fontsize=12, color=INK, va="top")
ax.text(pd.Timestamp("2026-07-18"), 17, "Implied by\nVCX's price", color=ACCENT, fontsize=12.5,
        fontweight="bold", va="center")
ax.text(pd.Timestamp("2026-04-01"), 3.6, "Hyperliquid perp", fontsize=12.5, color=INK, fontweight="bold", va="center")
ax.set_ylim(-3, 50); ax.set_yticks([0, 10, 20, 30, 40]); ax.set_yticklabels(["$0", "$10T", "$20T", "$30T", "$40T"])
month_axis(ax)
vline(ax, SPACEX_IPO, "SpaceX IPO", 0.97); vline(ax, ANTH_IPO, "Anthropic\nIPO", 0.97, ha="right")
frame(fig, f"VCX's price said Anthropic was worth ${imp.max():.1f}T",
      "Anthropic's value backed out of a listed fund's price vs a perp, 2026",
      "Source: Yahoo, Hyperliquid, fund NAV reports and holdings. Look-through NAV model.",
      top=0.80, bottom=0.12, tsize=20)
fig.savefig(FIG / "fig1_headline_implied_anthropic.png", dpi=150)
plt.close(fig)

# 2. Premium on reported NAV, three funds, small multiples
p = pd.read_csv(OUT / "premium_panel.csv", parse_dates=["date"])
fig, axes = plt.subplots(1, 3, figsize=(10, 4.6), dpi=170, sharex=True)
for ax, f in zip(axes, ["VCX", "DXYZ", "RVI"]):
    g = p[p.fund == f].set_index("date").prem_reported * 100
    g = g.loc["2025-07-01":]
    ax.plot(g.index, g, color=ACCENT, lw=1.8)
    ax.axhline(0, color=GRAY, lw=1)
    ax.axvline(SPACEX_IPO, color=GRAY, lw=1, ls=(0, (3, 3)))
    ax.set_title(f, loc="left", fontsize=14, fontweight="bold", color=INK)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"{x:+,.0f}%" if x else "0"))
    ax.set_xlim(pd.Timestamp("2025-07-01"), pd.Timestamp("2026-12-10"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b\n%Y"))
    mx = g.idxmax()
    ax.annotate(f"{g.max():+,.0f}%", (mx, g.max()), xytext=(6, -2), textcoords="offset points", fontsize=11.5, color=INK, va="top")
    ax.annotate(f"{g.iloc[-1]:+.0f}%", (g.index[-1], g.iloc[-1]), xytext=(-4, -14), textcoords="offset points",
                fontsize=11.5, color=INK, ha="right")
    print(f"[fig2] {f}: max premium {g.max():.0f}% on {mx.date()}, last {g.iloc[-1]:.0f}% on {g.index[-1].date()}")
axes[1].text(SPACEX_IPO, 0.97, " SpaceX IPO", transform=axes[1].get_xaxis_transform(), fontsize=10.5, color=INK2, va="top")
frame(fig, "From 20 times NAV to a 30% discount",
      "Share price over last published NAV, minus 1. Each panel has its own scale.",
      "Source: Yahoo daily closes; quarterly NAVs from SEC XBRL and fund reports (14 observations).", top=0.76, bottom=0.17)
fig.subplots_adjust(wspace=0.5, left=0.105, right=0.97)
fig.savefig(FIG / "fig2_premium_to_nav.png")
plt.close(fig)

# 3. NAV re-marks and round news vs the price reaction (US funds)
k = pd.read_csv(OUT / "k3_events.csv")
fig, ax = plt.subplots(figsize=(8, 5.6), dpi=180)
nav_ev, rnd = k[k.type == "NAV published"], k[k.type != "NAV published"]
lim = 80
ax.plot([0, lim], [0, lim], color=GRAY, lw=1, ls=(0, (3, 3)))
ax.text(62, 50, "if price moved one\nfor one with NAV", color=INK2, fontsize=11.5, ha="left", va="top")
ax.axhline(0, color=GRAY, lw=1)
ax.scatter(rnd.implied_nav_move * 100, rnd.AR_0_1 * 100, s=70, facecolor="white", edgecolor=INK2, lw=1.5, zorder=3,
           label="Funding round or tender (implied NAV move)")
ax.scatter(nav_ev.implied_nav_move * 100, nav_ev.AR_0_1 * 100, s=80, color=ACCENT, edgecolor="white", lw=1.5, zorder=4,
           label="Fund publishes a re-marked NAV")
ax.set_xlim(-3, lim); ax.set_ylim(-30, lim)
ax.set_xlabel("Change in NAV (%)"); ax.set_ylabel("Price move vs QQQ, day 0 to +1 (%)")
ax.grid(axis="x", color="#ececec")
ax.legend(loc="upper left", fontsize=11.5, handletextpad=0.3)
print(f"[fig3] NAV events n={len(nav_ev)} mean NAV move {nav_ev.implied_nav_move.mean()*100:.1f}% mean AR {nav_ev.AR_0_1.mean()*100:.1f}%;"
      f" round events n={len(rnd)} mean move {rnd.implied_nav_move.mean()*100:.1f}% mean AR {rnd.AR_0_1.mean()*100:.1f}%")
frame(fig, "Higher NAVs did not lift fund prices on average",
      f"VCX, DXYZ and RVI: {len(k)} days when the value of holdings was re-marked",
      "Source: fund NAV releases, funding-round dates, Yahoo prices. Price move = fund minus QQQ log return.",
      top=0.83, bottom=0.14)
fig.subplots_adjust(left=0.12)
fig.savefig(FIG / "fig3_remarks_vs_price.png")
plt.close(fig)

# 4. UK trusts around the SpaceX listing: NAV vs share price, indexed at the S-1 (20 May 2026)
UKCSV = ROOT / "data" / "uk_trusts_spacex.csv"
names = {"SMT": "Scottish Mortgage\n~22% in SpaceX at listing", "EWI": "Edinburgh Worldwide\n~23% in SpaceX at listing", "USA": "Baillie Gifford US Growth\n~17% in SpaceX at listing"}
if (TRUST / "scripts" / "analysis.py").exists():
    # Rebuild the small series from the companion pilot, then save it so this repo runs on its own.
    sys.dont_write_bytecode = True  # do not write into the trust_ipo_reveal folder
    sys.path.insert(0, str(TRUST / "scripts"))
    import analysis as T  # noqa: E402  (trust_ipo_reveal/scripts/analysis.py; read-only use)
    px, nav, _ = T.load()
    ctrl = T.control(px)
    rows = []
    for t in names:
        df = T.trust_frame(px, nav, t, ctrl)
        rows.append(df.loc["2025-01-01":"2026-07-31", ["ln", "lp"]].assign(trust=t))
    pd.concat(rows).rename_axis("date").reset_index().to_csv(UKCSV, index=False)
uk = pd.read_csv(UKCSV, parse_dates=["date"])
# UK summary: log premium path and start-date dependence, written to output/uk_summary.md
L = ["# UK trusts around the SpaceX listing (log changes, %; premium = log(price/NAV))", ""]
for t in names:
    d = uk[uk.trust == t].set_index("date")[["ln", "lp"]].dropna(); pm = (d.lp - d.ln) * 100
    at = lambda x, k: x.loc[:k].iloc[-1]
    L.append(f"{t}: 2025 premium mean {pm.loc['2025'].mean():+.1f}, sd {pm.loc['2025'].std():.1f} (n = {pm.loc['2025'].size}); "
             + ", ".join(f"{k}: {at(pm, k):+.1f}" for k in ["2026-03-03", "2026-04-15", "2026-05-20", "2026-06-15", "2026-07-10"]))
    n15 = at(d, "2026-06-15").ln; p20 = at(d, "2026-05-20").lp
    L.append(f"  20 May price against the 15 Jun NAV (after the SpaceX re-mark): log premium {100*(p20-n15):+.1f}")
    for st in ["2026-03-03", "2026-04-01", "2026-04-15"]:
        a_, m_, b_, e_ = at(d, st), at(d, "2026-05-20"), at(d, "2026-06-15"), at(d, "2026-07-10")
        L.append(f"  from {st}: to 20 May NAV {100*(m_.ln-a_.ln):+.1f} price {100*(m_.lp-a_.lp):+.1f}; "
                 f"20 May to 15 Jun NAV {100*(b_.ln-m_.ln):+.1f} price {100*(b_.lp-m_.lp):+.1f}; to 10 Jul NAV {100*(e_.ln-a_.ln):+.1f} price {100*(e_.lp-a_.lp):+.1f}")
(OUT / "uk_summary.md").write_text("\n".join(L) + "\n"); print("\n".join(L))
fig, axes = plt.subplots(1, 3, figsize=(10, 4.6), dpi=170, sharey=True)
for ax, t in zip(axes, names):
    df = uk[uk.trust == t].set_index("date")[["ln", "lp"]]
    d = df.loc["2026-03-03":"2026-07-10", ["ln", "lp"]].copy()
    df = df.dropna(subset=["ln", "lp"])                 # anchors and window ends: days with both a NAV and a price
    a = df.loc[:"2026-03-03"].iloc[-1]
    n = (d.ln - a.ln).dropna() * 100
    pr = (d.lp - a.lp) * 100
    ax.plot(n.index, n, color=ACCENT, lw=2)
    ax.plot(pr.index, pr, color=INK, lw=1.6)
    ax.axhline(0, color=GRAY, lw=1)
    ax.axvline(SPACEX_IPO, color=GRAY, lw=1, ls=(0, (3, 3)))
    m_ = df.loc[:"2026-05-20"].iloc[-1]; b = df.loc[:"2026-06-15"].iloc[-1]; e = df.loc[:"2026-07-10"].iloc[-1]
    print(f"[fig4] {t}: 3 Mar -> 20 May NAV {100*(m_.ln-a.ln):+.1f}% price {100*(m_.lp-a.lp):+.1f}%; 20 May -> 15 Jun NAV "
          f"{100*(b.ln-m_.ln):+.1f}% price {100*(b.lp-m_.lp):+.1f}%; 3 Mar -> 10 Jul NAV {100*(e.ln-a.ln):+.1f}% price {100*(e.lp-a.lp):+.1f}% (log)")
    ax.axvline(pd.Timestamp("2026-05-20"), color=GRAY, lw=1, ls=(0, (1, 2)))
    ax.set_title(names[t], loc="left", fontsize=12, fontweight="bold", color=INK)
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[3, 4, 5, 6, 7]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"{x:+.0f}%" if x else "0"))
axes[0].text(pd.Timestamp("2026-03-06"), 27, "Share price", color=INK, fontsize=12.5, fontweight="bold")
axes[0].text(pd.Timestamp("2026-03-06"), 22, "NAV", color=ACCENT, fontsize=12.5, fontweight="bold")
axes[1].text(SPACEX_IPO, 0.05, " IPO", transform=axes[1].get_xaxis_transform(), fontsize=10.5, color=INK2)
axes[1].text(pd.Timestamp("2026-05-20"), 0.05, "S-1 ", transform=axes[1].get_xaxis_transform(), fontsize=10.5, color=INK2, ha="right")
frame(fig, "UK trusts: prices ran ahead of NAV, then NAV caught up",
      "Log change since 3 March 2026. Dotted line: public S-1 (20 May). Dashed: first trade (12 Jun).",
      "Source: daily NAV announcements (investegate.co.uk), Yahoo prices. From the trust_ipo_reveal pilot.", top=0.72, bottom=0.14)
fig.subplots_adjust(wspace=0.12, left=0.07)
fig.savefig(FIG / "fig4_uk_trusts_spacex.png")
plt.close(fig)
print("wrote", *sorted(x.name for x in FIG.glob("*.png")))
