"""Numbers and charts for the online dashboard (site/dashboard.qmd).

Everything here reads the cached FRED CSVs in site/data/fred, so the dashboard is a
snapshot of the cache. Locally it refreshes when fetch_data.py runs and the book is rebuilt;
the published page is re-rendered every morning by the public repository's Action
(site/.github/workflows/dashboard.yml), which fetches only the series quoted here and in
dashboard.qmd (fetch_data.py --dashboard), so a new series must also be in series.yaml. Appendix C documents every indicator, its source, and its
transformation; the series IDs here match it.

The page imports this module, builds the tiles and tables as HTML, and draws the charts
with Plotly in the book's house style.
"""
from __future__ import annotations

import html
from datetime import date
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

import mb_theme  # noqa: F401  registers the book's "mb" chart template (site/mb_theme.py)

DATA = Path(__file__).resolve().parents[1] / "data" / "fred"

# The book's palette and its roles (TEAL main, COPPER highlight, LIGHT = sage comparison) live in
# site/mb_theme.py; INK and GRAY for text and context, RULE for axes.
from mb_theme import TEAL, COPPER, INDIGO, GOLD, PLUM, GREEN, BLUE, RED, GRAY, LIGHT, RULE, CARD
from mb_theme import TEXT as INK

# FOMC meeting dates (second day, when the decision is announced). From
# federalreserve.gov/monetarypolicy/fomccalendars.htm; 2026 checked 2026-10-25, 2027 added
# 2026-12-04 (page last updated 2026-11-18; 2027's last meeting is in November, and the Fed
# lists a two-day meeting on January 25-26, 2028). Add the next year's dates when the Fed
# publishes them; after the last date the page links to the calendar.
FOMC_DECISIONS = ["2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29",
                  "2026-09-16", "2026-10-28", "2026-12-09",
                  "2027-01-27", "2027-03-17", "2027-04-28", "2027-06-09", "2027-07-28",
                  "2027-09-15", "2027-10-27", "2027-11-17"]
# Meetings with a Summary of Economic Projections (the calendar's asterisks). As of 2026-12-04
# the Fed had not yet marked 2027's; add them when it does.
SEP_MEETINGS = {"2026-03-18", "2026-06-17", "2026-09-16", "2026-12-09"}

FRED_URL = "https://fred.stlouisfed.org/series/{}"


# ---- reading and transforming ------------------------------------------------------

_cache: dict[str, pd.Series] = {}


def fred(series_id: str) -> pd.Series:
    """One cached FRED series, indexed by date."""
    if series_id not in _cache:
        df = pd.read_csv(DATA / f"{series_id}.csv", parse_dates=["date"])
        _cache[series_id] = df.set_index("date")[series_id].sort_index()
    return _cache[series_id]


def _lag(s: pd.Series, **offset) -> pd.Series:
    """The value `offset` earlier, matched by date, so a missing month (FRED has no
    October 2025 CPI) gives a gap instead of a shifted comparison."""
    past = s.copy()
    past.index = past.index + pd.DateOffset(**offset)
    return past.reindex(s.index)


def yoy(series_id: str) -> pd.Series:
    """Percent change from a year earlier (monthly or quarterly series)."""
    s = fred(series_id)
    return ((s / _lag(s, years=1) - 1) * 100).dropna()


def annualized(series_id: str, months: int = 3) -> pd.Series:
    """Compounded annual rate of change over the last `months` months."""
    s = fred(series_id)
    return (((s / _lag(s, months=months)) ** (12 / months) - 1) * 100).dropna()


def monthly_mean(series_id: str) -> pd.Series:
    """A daily or weekly series averaged to months (dated the first of the month)."""
    s = fred(series_id)
    return s.resample("MS").mean().dropna()


def payroll_change() -> pd.Series:
    """Monthly change in nonfarm payrolls, thousands (jobs added, not the level)."""
    s = fred("PAYEMS").asfreq("MS")
    return s.diff().dropna()


def openings_per_unemployed() -> pd.Series:
    """Job openings per unemployed worker (JOLTS openings / CPS unemployment level)."""
    return (fred("JTSJOL") / fred("UNEMPLOY")).dropna()


def real_policy_rate_backward() -> pd.Series:
    """Effective fed funds (monthly average) minus core PCE inflation over the past year."""
    return (monthly_mean("DFF") - yoy("PCEPILFE")).dropna()


def real_policy_rate_forward() -> pd.Series:
    """Effective fed funds (monthly average) minus the Cleveland Fed's 1-year expected inflation."""
    return (monthly_mean("DFF") - fred("EXPINF1YR")).dropna()


# ---- formatting -------------------------------------------------------------------

def period_label(d: pd.Timestamp, freq: str) -> str:
    """'Aug 2026' for monthly data, 'Q2 2026' for quarterly, 'Oct 22, 2026' for daily/weekly."""
    if freq == "Q":
        return f"Q{(d.month - 1) // 3 + 1} {d.year}"
    if freq == "M":
        return d.strftime("%b %Y")
    return f"{d.strftime('%b')} {d.day}, {d.year}"


def fmt(v: float, kind: str) -> str:
    if pd.isna(v):
        return "–"
    if kind == "pct1":
        return f"{v:.1f}%"
    if kind == "pct2":
        return f"{v:.2f}%"
    if kind == "pp":
        return f"{v:.2f} pp"
    if kind == "net":
        return "0.0" if abs(v) < 0.05 else f"{v:+.1f}"
    if kind == "jobs":
        return f"{v:+,.0f}k"
    if kind == "ratio":
        return f"{v:.2f}"
    if kind == "thousands":
        return f"{v:,.0f}k"
    if kind == "claims":
        return f"{v / 1000:,.0f}k"
    if kind == "index":
        return f"{v:,.1f}"
    if kind == "index0":
        return f"{v:,.0f}"
    if kind == "dollars":
        return f"${v:,.0f}"
    if kind == "nfci":
        return f"{v:+.2f}"
    return f"{v:,.2f}"


def year_ago(s: pd.Series) -> float:
    """The value on or just before the date one year before the latest observation."""
    target = s.index[-1] - pd.DateOffset(years=1)
    earlier = s.loc[:target]
    return earlier.iloc[-1] if len(earlier) else float("nan")


def spark_svg(s: pd.Series, years: int = 5, width: int = 132, height: int = 34,
              ref: float | None = None) -> str:
    """A small inline SVG sparkline: the last `years` years, a muted line, the latest
    point marked, and an optional dashed reference line (a target or a zero line)."""
    s = s.loc[s.index[-1] - pd.DateOffset(years=years):]
    if len(s) > 160:                      # daily or weekly: thin to monthly averages
        s = s.resample("MS").mean().dropna()
    lo, hi = s.min(), s.max()
    if ref is not None:
        lo, hi = min(lo, ref), max(hi, ref)
    pad = (hi - lo) * 0.12 or 1.0
    lo, hi = lo - pad, hi + pad
    n = len(s) - 1 or 1

    def xy(i, v):
        return 3 + i * (width - 9) / n, height - 3 - (v - lo) * (height - 6) / (hi - lo)

    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (xy(i, v) for i, v in enumerate(s.values)))
    lx, ly = xy(n, s.values[-1])
    ref_line = ""
    if ref is not None:
        _, ry = xy(0, ref)
        ref_line = (f'<line x1="0" x2="{width}" y1="{ry:.1f}" y2="{ry:.1f}" class="spark-ref"/>')
    return (f'<svg class="spark" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
            f'aria-hidden="true">{ref_line}<polyline points="{pts}" class="spark-line"/>'
            f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="3.5" class="spark-dot"/></svg>')


# ---- tiles and detail rows --------------------------------------------------------

def tile(label: str, s: pd.Series, kind: str, freq: str, code: str, note: str = "",
         ref: float | None = None, delta_kind: str | None = None) -> str:
    """One stat tile: label, latest value, its date, the change from a year earlier, a
    sparkline, and a one-line note (a benchmark or how the number is built)."""
    s = s.dropna()
    latest, then = s.iloc[-1], year_ago(s)
    dk = delta_kind or kind
    if kind in ("pct1", "pct2", "pp", "ratio", "net", "nfci"):
        diff = latest - then
        unit = "pp" if kind in ("pct1", "pct2", "pp") else ""
        delta = f"{'+' if diff >= 0 else '−'}{abs(diff):.{1 if kind in ('pct1', 'net') else 2}f}{(' ' + unit) if unit else ''} vs. a year earlier"
    else:
        delta = f"{fmt(then, dk)} a year earlier"
    codes = " ".join(f'<a href="{FRED_URL.format(c)}" target="_blank" rel="noopener">{c}</a>'
                     for c in code.split("+"))
    return f"""<div class="tile">
  <div class="tile-label">{html.escape(label)}</div>
  <div class="tile-row"><div class="tile-value">{fmt(latest, kind)}</div>{spark_svg(s, ref=ref)}</div>
  <div class="tile-meta"><span>{period_label(s.index[-1], freq)}</span><span class="dot">·</span><span>{delta}</span></div>
  {f'<div class="tile-note">{note}</div>' if note else ''}
  <div class="tile-code">{codes}</div>
</div>"""


def row(name: str, s: pd.Series, kind: str, freq: str, code: str, how: str) -> str:
    """One row of a detail table."""
    s = s.dropna()
    if code.startswith("http"):
        src = f'<a href="{code}" target="_blank" rel="noopener">source</a>'
    else:
        src = " ".join(f'<a href="{FRED_URL.format(c)}" target="_blank" rel="noopener"><code>{c}</code></a>'
                       for c in code.split("+"))
    return (f"<tr><th scope='row'>{html.escape(name)}<span class='how'>{html.escape(how)}</span></th>"
            f"<td class='num'>{fmt(s.iloc[-1], kind)}</td><td class='date'>{period_label(s.index[-1], freq)}</td>"
            f"<td class='num muted'>{fmt(year_ago(s), kind)}</td><td class='code'>{src}</td></tr>")


def table(rows: list[str], caption: str) -> str:
    return (f"<div class='dtable-wrap'><table class='dtable'><caption>{caption}</caption>"
            "<thead><tr><th scope='col'>Indicator</th><th scope='col' class='num'>Latest</th>"
            "<th scope='col'>As of</th><th scope='col' class='num'>Year earlier</th>"
            "<th scope='col'>Series</th></tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>")


def external(rows: list[tuple[str, str, str]]) -> str:
    """Sources that are not on FRED: name, what it adds, link."""
    items = "".join(f"<li><a href='{u}' target='_blank' rel='noopener'>{html.escape(n)}</a> — {html.escape(w)}</li>"
                    for n, w, u in rows)
    return f"<div class='external'><div class='external-hd'>Not on FRED</div><ul>{items}</ul></div>"


# ---- the policy header --------------------------------------------------------------

def policy_header(today: date | None = None) -> dict:
    """The target range, when it last changed, the two real-rate measures, and the next meeting."""
    upper, lower = fred("DFEDTARU"), fred("DFEDTARL")
    changes = upper[upper.diff().fillna(0) != 0]
    last = changes.index[-1]
    move = upper.loc[last] - upper.loc[:last].iloc[-2]
    today = pd.Timestamp(today or date.today())
    upcoming = [pd.Timestamp(d) for d in FOMC_DECISIONS if pd.Timestamp(d) >= today.normalize()]
    nxt = upcoming[0] if upcoming else None
    return dict(
        range=f"{lower.iloc[-1]:.2f}–{upper.iloc[-1]:.2f}%",
        asof=period_label(upper.index[-1], "D"),
        last_move=f"{'Raised' if move > 0 else 'Lowered'} {abs(move) * 100:.0f} bp, effective {period_label(last, 'D')}",
        last_move_up=move > 0,
        effr=fmt(fred("DFF").iloc[-1], "pct2"),
        real_back=real_policy_rate_backward(),
        real_fwd=real_policy_rate_forward(),
        next_meeting=(f"{nxt.strftime('%B')} {nxt.day}" + (" (with projections)" if nxt.strftime('%Y-%m-%d') in SEP_MEETINGS else "")) if nxt else None,
        longrun=fred("FEDTARMDLR").iloc[-1],
        target_hist=upper.loc["2019-01-01":],
        lower_hist=lower.loc["2019-01-01":],
    )


# ---- charts -------------------------------------------------------------------------

TIME_BUTTONS = [dict(count=2, label="2Y", step="year", stepmode="backward"),
                dict(count=5, label="5Y", step="year", stepmode="backward"),
                dict(step="all", label="All")]


def recession_bands(fig: go.Figure, start: str) -> None:
    rec = fred("USREC").loc[start:]
    on = None
    for d, v in rec.items():
        if v == 1 and on is None:
            on = d
        if v == 0 and on is not None:
            fig.add_vrect(x0=on, x1=d, fillcolor="#E9EDEE", opacity=1, line_width=0, layer="below")
            on = None


def style(fig: go.Figure, height: int = 330, buttons: bool = True, start: str | None = None) -> go.Figure:
    fig.update_layout(
        template="mb", height=height, hovermode="x unified",
        font=dict(family="Source Sans 3, Segoe UI, sans-serif", size=13, color=INK),
        margin=dict(l=8, r=12, t=36, b=8), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", y=-0.12, yanchor="top", x=0, font=dict(size=12),
                    entrywidth=150, entrywidthmode="pixels"),
        hoverlabel=dict(bgcolor=CARD, bordercolor=RULE, font=dict(color=INK)))
    fig.update_xaxes(showgrid=False, linecolor=RULE, ticks="outside", tickcolor=RULE)
    fig.update_yaxes(gridcolor="#E3E7E8", zeroline=False)
    if buttons:
        fig.update_xaxes(rangeselector=dict(buttons=TIME_BUTTONS, x=0, y=1.02, yanchor="bottom",
                                            bgcolor="#F3F5F5", activecolor="#DDE3E4", font=dict(size=11)))
        if start:
            fig.update_xaxes(range=[pd.Timestamp(start), pd.Timestamp.today().normalize() + pd.DateOffset(months=1)])
    return fig


def ref_line(fig: go.Figure, y: float, text: str) -> None:
    fig.add_hline(y=y, line=dict(color=GRAY, dash="dot", width=1), annotation_text=text,
                  annotation_position="top left", annotation_font=dict(size=11, color=GRAY))


def line(fig, s, name, color, width=2, fmt_="%{y:.1f}%", dash=None):
    fig.add_scatter(x=s.index, y=s, name=name, mode="lines",
                    line=dict(color=color, width=width, dash=dash, shape="linear"),
                    hovertemplate=fmt_ + "<extra>" + name + "</extra>")


def chart_inflation() -> go.Figure:
    fig = go.Figure()
    start = "2019-01-01"
    line(fig, yoy("PCEPI").loc[start:], "PCE, 12 months", LIGHT)
    line(fig, yoy("PCEPILFE").loc[start:], "Core PCE, 12 months", TEAL, 2.5)
    line(fig, annualized("PCEPILFE", 3).loc[start:], "Core PCE, 3 months", COPPER, 1.6)
    ref_line(fig, 2, "2% target")
    fig.update_yaxes(ticksuffix="%")
    return style(fig, start="2021-01-01")


def chart_expectations() -> go.Figure:
    fig = go.Figure()
    start = "2015-01-01"
    line(fig, fred("MICH").loc[start:], "Households, 1 yr", COPPER)
    line(fig, fred("EXPINF1YR").loc[start:], "Model, 1 yr", INDIGO)
    line(fig, monthly_mean("T5YIFR").loc[start:], "Markets, 5–10 yrs", TEAL, 2.5)
    ref_line(fig, 2, "2%")
    fig.update_yaxes(ticksuffix="%")
    return style(fig, start="2019-01-01")


def chart_payrolls() -> go.Figure:
    fig = go.Figure()
    start = "2023-01-01"
    jobs = payroll_change().loc[start:]
    avg = jobs.rolling(3).mean()
    fig.add_bar(x=jobs.index, y=jobs, name="Jobs added that month", marker=dict(color="#9CCACC", cornerradius=3),
                hovertemplate="%{y:+,.0f}k<extra>Jobs added</extra>")
    line(fig, avg, "3-month average", TEAL, 2.5, "%{y:+,.0f}k")
    fig.update_yaxes(ticksuffix="k", zeroline=True, zerolinecolor=RULE)
    fig.update_layout(bargap=0.35)
    return style(fig, buttons=False)


def chart_tightness() -> go.Figure:
    fig = go.Figure()
    vu = openings_per_unemployed()
    recession_bands(fig, "2001-01-01")
    line(fig, vu, "Job openings per unemployed worker", TEAL, 2.5, "%{y:.2f}")
    ref_line(fig, 1, "one opening per job seeker")
    fig.update_layout(showlegend=False)
    return style(fig, start="2015-01-01")


def chart_demand() -> go.Figure:
    fig = go.Figure()
    start = "2022-01-01"
    gdp = fred("A191RL1Q225SBEA").loc[start:]
    pdp = fred("PB0000031Q225SBEA").loc[start:]
    mid = gdp.index + pd.DateOffset(days=45)          # center each quarter's bars in the quarter
    labels = [period_label(d, "Q") for d in gdp.index]
    fig.add_bar(x=mid, y=gdp.values, name="Real GDP", customdata=labels,
                marker=dict(color=LIGHT, cornerradius=3), hovertemplate="%{y:.1f}%<extra>Real GDP</extra>")
    fig.add_bar(x=mid, y=pdp.values, name="Private domestic demand", customdata=labels,
                marker=dict(color=TEAL, cornerradius=3),
                hovertemplate="%{y:.1f}%<extra>Private domestic demand</extra>")
    fig.update_yaxes(ticksuffix="%", zeroline=True, zerolinecolor=RULE)
    fig.update_xaxes(tickformat="%Y", dtick="M12", hoverformat="Q%q %Y")
    fig.update_layout(barmode="group", bargap=0.25, bargroupgap=0.06)
    return style(fig, buttons=False)


def chart_housing() -> go.Figure:
    fig = go.Figure()
    start = "2015-01-01"
    recession_bands(fig, start)
    line(fig, fred("PERMIT").loc[start:], "Building permits", COPPER, 1.8, "%{y:,.0f}k")
    line(fig, fred("HOUST").loc[start:], "Housing starts", TEAL, 2.5, "%{y:,.0f}k")
    fig.update_yaxes(ticksuffix="k")
    return style(fig, start="2019-01-01")


def chart_curve() -> go.Figure:
    tenors = [("DGS1MO", "1M", 1 / 12), ("DGS3MO", "3M", 0.25), ("DGS6MO", "6M", 0.5), ("DGS1", "1Y", 1),
              ("DGS2", "2Y", 2), ("DGS5", "5Y", 5), ("DGS10", "10Y", 10), ("DGS20", "20Y", 20), ("DGS30", "30Y", 30)]
    last = fred("DGS10").index[-1]
    fig = go.Figure()
    for when, name, color, width in [(last - pd.DateOffset(years=1), "A year earlier", LIGHT, 2),
                                     (last, "Latest", TEAL, 2.5)]:
        ys = [fred(c).loc[:when].iloc[-1] for c, _, _ in tenors]
        fig.add_scatter(x=[t for _, t, _ in tenors], y=ys, mode="lines+markers",
                        name=period_label(fred('DGS10').loc[:when].index[-1], 'D'),
                        line=dict(color=color, width=width), marker=dict(size=8, color=color, line=dict(color="white", width=2)),
                        hovertemplate="%{y:.2f}%<extra>" + name + "</extra>")
    fig.update_yaxes(ticksuffix="%")
    fig.update_xaxes(type="category")
    return style(fig, buttons=False)


def chart_lending() -> go.Figure:
    fig = go.Figure()
    start = "2000-01-01"
    recession_bands(fig, start)
    line(fig, fred("DRTSCILM").loc[start:], "Business loans", TEAL, 2.5, "%{y:+.1f}")
    line(fig, fred("DRTSCLCC").loc[start:], "Credit cards", COPPER, 1.8, "%{y:+.1f}")
    fig.add_hline(y=0, line=dict(color=GRAY, width=1))
    return style(fig, start="2006-01-01")


def policy_svg(upper: pd.Series, lower: pd.Series, width: int = 420, height: int = 120) -> str:
    """The target range since 2019 as a stepped band, with the current range labeled."""
    up = upper.resample("W").last().ffill()
    lo = lower.resample("W").last().ffill()
    top = max(6.0, float(up.max()) + 0.5)
    n = len(up) - 1

    def x(i):
        return 4 + i * (width - 8) / n

    def y(v):
        return 8 + (top - v) * (height - 26) / top

    upper_pts = [f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(up.values)]
    lower_pts = [f"{x(i):.1f},{y(v):.1f}" for i, v in reversed(list(enumerate(lo.values)))]
    grid = "".join(f'<line x1="0" x2="{width}" y1="{y(g):.1f}" y2="{y(g):.1f}" class="pol-grid"/>'
                   f'<text x="{width}" y="{y(g) - 3:.1f}" class="pol-tick" text-anchor="end">{g:.0f}%</text>'
                   for g in range(0, int(top) + 1, 2))
    years = "".join(f'<text x="{x(up.index.get_indexer([pd.Timestamp(f"{yr}-01-01")], method="nearest")[0]):.1f}" '
                    f'y="{height - 4}" class="pol-tick" text-anchor="middle">{yr}</text>'
                    for yr in range(up.index[0].year + 1, up.index[-1].year + 1, 2))
    return (f'<svg class="pol-svg" viewBox="0 0 {width} {height}" role="img" '
            f'aria-label="Federal funds target range since 2019">{grid}'
            f'<polygon points="{" ".join(upper_pts + lower_pts)}" class="pol-band"/>'
            f'<polyline points="{" ".join(upper_pts)}" class="pol-edge"/>'
            f'<circle cx="{x(n):.1f}" cy="{y(up.values[-1]):.1f}" r="4" class="pol-dot"/>{years}</svg>')
