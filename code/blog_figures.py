"""Inline SVG charts for the nyxius.io blog post (dark site: white and grey on black).

Run: python3 code/blog_figures.py -> figures/blog/*.svg
"""
import math
import pathlib

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
BLOG = ROOT / "figures" / "blog"
BLOG.mkdir(parents=True, exist_ok=True)

W, H = 660, 360
L, R, T, B = 70, 640, 40, 300
FONT = 'font-family="Source Serif 4, Georgia, serif"'
GRID, MUTED, INK, BAND = "#2a2a2a", "#8c8c8c", "#ffffff", "#5a5a5a"


def svg_chart(series, x0, x1, y0, y1, yticks, ylab, xticks, label, logy=False, legend=(), vlines=(), notes=()):
    """series: list of (dates, values, stroke, width, dash). Dates are pandas Timestamps."""
    t0, t1 = x0.value, x1.value
    fy = (lambda v: math.log10(v)) if logy else (lambda v: v)
    Y0, Y1 = fy(y0), fy(y1)

    def X(d):
        return L + (d.value - t0) / (t1 - t0) * (R - L)

    def Y(v):
        return B - (fy(v) - Y0) / (Y1 - Y0) * (B - T)

    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{label}" {FONT}>']
    for v in yticks:
        y = Y(v)
        out.append(f'<line x1="{L}" x2="{R}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        out.append(f'<text x="{L-8}" y="{y+4:.1f}" font-size="12" fill="{MUTED}" text-anchor="end">{ylab(v)}</text>')
    for d, txt in xticks:
        out.append(f'<text x="{X(d):.1f}" y="{B+20}" font-size="12" fill="{MUTED}" text-anchor="middle">{txt}</text>')
    for d, txt in vlines:
        x = X(d)
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{T}" y2="{B}" stroke="{MUTED}" stroke-dasharray="3 3"/>')
        if x > R - 110:  # near the right edge: put the label to the left of the line
            out.append(f'<text x="{x-4:.1f}" y="{T+12}" font-size="12" fill="{MUTED}" text-anchor="end">{txt}</text>')
        else:
            out.append(f'<text x="{x+4:.1f}" y="{T+12}" font-size="12" fill="{MUTED}">{txt}</text>')
    for dates, vals, stroke, width, dash in series:
        pts, segs = [], []
        for d, v in zip(dates, vals):
            if v is None or (isinstance(v, float) and (math.isnan(v) or (logy and v <= 0))):
                if pts:
                    segs.append(pts)
                pts = []
                continue
            yv = min(max(Y(v), T), B)
            pts.append(f"{X(d):.1f},{yv:.1f}")
        if pts:
            segs.append(pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        for s in segs:
            out.append(f'<polyline fill="none" stroke="{stroke}" stroke-width="{width}"{da} points="{" ".join(s)}"/>')
    lx = L
    for txt, stroke, dash in legend:
        da = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(f'<line x1="{lx}" x2="{lx+24}" y1="16" y2="16" stroke="{stroke}" stroke-width="2"{da}/>')
        out.append(f'<text x="{lx+30}" y="20" font-size="13" fill="{INK}">{txt}</text>')
        lx += 52 + 7.2 * len(txt)
    for x, y, txt in notes:
        out.append(f'<text x="{x}" y="{y}" font-size="12" fill="{MUTED}">{txt}</text>')
    out.append("</svg>")
    return "\n".join(out)


def months(start, end, fmt="%b", every=1):
    ds = pd.date_range(start, end, freq="MS")[::every]
    return [(d, d.strftime(fmt)) for d in ds]


# 1. VCX-implied Anthropic value vs the perp, log scale, $ trillions
v = pd.read_csv(OUT / "vcx_implied_anthropic.csv", parse_dates=["date"])
x0, x1 = pd.Timestamp("2026-03-15"), pd.Timestamp("2026-12-05")
fig1 = svg_chart(
    [
        (v.date, v.anthropic_perp_bn / 1000, MUTED, 2, None),
        (v.date, v.implied_anthropic_bn / 1000, INK, 2, None),
    ],
    x0, x1, 0.1, 100, [0.1, 1, 10, 100],
    lambda t: f"${t:g}T", months("2026-04-01", "2026-12-01"),
    "Anthropic value implied by VCX's price against the Hyperliquid perp", logy=True,
    legend=[("Implied by VCX's price", INK, None), ("Perp on Anthropic's valuation", MUTED, None)],
    vlines=[(pd.Timestamp("2026-06-12"), "SpaceX IPO"), (pd.Timestamp("2026-11-19"), "Anthropic IPO")],
)

# 2. Premium to reported NAV, price / NAV on a log scale
p = pd.read_csv(OUT / "premium_panel.csv", parse_dates=["date"])
p = p[p.date >= "2025-06-01"]
styles = {"VCX": (INK, 2, None), "DXYZ": (MUTED, 2, None), "RVI": (INK, 1.6, "5 4")}
ser = []
for f, (c, w, d) in styles.items():
    s = p[p.fund == f].sort_values("date")
    ser.append((s.date, 1 + s.prem_reported, c, w, d))
fig2 = svg_chart(
    ser, pd.Timestamp("2025-06-01"), pd.Timestamp("2026-12-05"), 0.5, 25, [0.5, 1, 2, 5, 10, 20],
    lambda r: f"{r:g}×", [(d, l) for d, l in months("2025-07-01", "2026-12-01", "%b %y", 3)],
    "Share price divided by reported NAV for VCX, DXYZ and RVI", logy=True,
    legend=[("VCX", INK, None), ("DXYZ", MUTED, None), ("RVI", INK, "5 4")],
)

# 3. Scottish Mortgage around the SpaceX listing: NAV vs share price, log change since the S-1
uk = pd.read_csv(ROOT / "data" / "uk_trusts_spacex.csv", parse_dates=["date"])
s = uk[uk.trust == "SMT"].set_index("date").loc["2026-03-03":"2026-07-10"]
a = s.dropna(subset=["ln", "lp"]).iloc[0]
fig3 = svg_chart(
    [
        (s.index, (s.ln - a.ln) * 100, INK, 2, None),
        (s.index, (s.lp - a.lp) * 100, MUTED, 2, None),
    ],
    pd.Timestamp("2026-03-03"), pd.Timestamp("2026-07-10"), -5, 35, [0, 10, 20, 30],
    lambda t: f"{t:+.0f}%" if t else "0", [(pd.Timestamp(d), l) for d, l in
                                         [("2026-03-03", "3 Mar"), ("2026-05-01", "1 May"), ("2026-06-12", "12 Jun"), ("2026-07-01", "1 Jul")]],
    "Scottish Mortgage NAV and share price, log change since 3 March 2026",
    legend=[("NAV", INK, None), ("Share price", MUTED, None)],
    vlines=[(pd.Timestamp("2026-05-20"), "S-1"), (pd.Timestamp("2026-06-12"), "IPO")],
)

for name, svg in [("fig1_implied", fig1), ("fig2_premia", fig2), ("fig3_smt", fig3)]:
    (BLOG / f"{name}.svg").write_text(svg)
    print("wrote", name, len(svg))
