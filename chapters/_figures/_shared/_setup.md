```{python}
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
from plotly.subplots import make_subplots
from pathlib import Path

DATA = Path("@@DATA@@")   # cached FRED CSVs (site/data/fred), refreshed by data_scripts/fetch_data.py
FDIC = DATA.parent / "fdic"           # cached FDIC BankFind pulls (data_scripts/fetch_bankfind.py)
EXTERNAL = DATA.parent / "external"   # other sources; see site/data/external/README.md
HISTORY = DATA.parent / "history"     # long-run bank counts and failures (data_scripts/build_bank_history.py)

def fred(series_id):
    """Read one cached FRED series as a pandas Series indexed by date."""
    df = pd.read_csv(DATA / f"{series_id}.csv", parse_dates=["date"])
    return df.set_index("date")[series_id]

def yoy(series_id):
    """Percent change from the same date a year earlier, matched by date so a missing
    month (FRED has no October 2025 CPI) leaves a gap instead of shifting the comparison."""
    s = fred(series_id)
    year_ago = s.copy()
    year_ago.index = year_ago.index + pd.DateOffset(years=1)
    return ((s / year_ago.reindex(s.index) - 1) * 100).dropna().asfreq("MS")

def monthly(s):
    """Put a monthly series on a complete calendar so a missing month plots as a gap."""
    return s.asfreq("MS")

def bank(cert):
    """One bank's quarterly call-report fields from BankFind, indexed by report date."""
    df = pd.read_csv(FDIC / "banks" / f"{cert}.csv", parse_dates=["REPDTE"])
    return df.set_index("REPDTE").sort_index()

def band(name="band_3b_10b"):
    """Quarterly medians and means of FDIC ratios for one asset-size band."""
    df = pd.read_csv(FDIC / "bands" / f"{name}.csv", parse_dates=["REPDTE"])
    return df.set_index("REPDTE").sort_index()

# Colors carry meaning. TEAL is the main series, COPPER the one to notice, and LIGHT (gray)
# the comparison or context series; more categories take the rest in this order (the book's
# validated palette). INK is for text, GRAY for neutral marks, RULE for axes.
TEAL, COPPER, INDIGO, GOLD, PLUM, GREEN, BLUE, RED = (
    "#007C84", "#C07849", "#5C5FB8", "#B3860C", "#A0478A", "#3B9050", "#2F7FC8", "#C2453C")
INK, GRAY, LIGHT, RULE = "#1F2A2C", "#8A9496", "#A3ADB0", "#B5BDBF"
INK2, GRID = "#4A5557", "#E3E7E8"
# Text-safe versions for labels written in a series' own color.
LABEL_COLOR = {TEAL: "#0E6268", COPPER: "#9A5B33", GOLD: "#8A6709", LIGHT: "#637072"}

# The book's chart template, on a white page: light horizontal gridlines, a dark zero line,
# no y-axis line or ticks, short ticks on the x axis. The chart's title, subtitle (the
# measure and its units), and source sit in the page around the chart, not in it.
mb = go.layout.Template(pio.templates["plotly_white"])
mb.layout.update(
    font=dict(family="Source Sans 3, Segoe UI, sans-serif", size=14, color=INK),
    colorway=[TEAL, COPPER, INDIGO, GOLD, PLUM, GREEN, BLUE, RED],
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    title=dict(font=dict(size=15, color="#142022"), x=0, xanchor="left"),
    legend=dict(font=dict(color=INK2), bgcolor="rgba(0,0,0,0)"),
    hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=RULE, font=dict(color=INK)))
mb.layout.annotationdefaults.update(font=dict(size=12.5, color=INK2), arrowcolor=GRAY,
                                    arrowwidth=1, arrowhead=0)
mb.layout.xaxis.update(showgrid=False, showline=True, linecolor=RULE, ticks="outside", ticklen=4,
                       tickcolor=RULE, zeroline=True, zerolinecolor=INK, zerolinewidth=1,
                       tickfont=dict(color=INK2), title=dict(font=dict(color=INK2)))
mb.layout.yaxis.update(gridcolor=GRID, showline=False, ticks="", zeroline=True, zerolinecolor=INK,
                       zerolinewidth=1, tickfont=dict(color=INK2), title=dict(font=dict(color=INK2)))
pio.templates["mb"] = mb
pio.templates.default = "mb"

def recession_bands(fig, start, **kw):
    """Shade NBER recessions (FRED USREC) from `start` onward."""
    rec = fred("USREC").loc[start:]
    spans, on = [], None
    for d, v in rec.items():
        if v == 1 and on is None:
            on = d
        if v == 0 and on is not None:
            spans.append((on, d))
            on = None
    for a, b in spans:
        fig.add_vrect(x0=a, x1=b, fillcolor="#E9EDEE", opacity=1, line_width=0,
                      layer="below", **kw)

def house_style(fig, height):
    fig.update_layout(template="mb", height=height, hovermode="x unified",
                      font=dict(family="Source Sans 3, Segoe UI, sans-serif", size=14, color=INK),
                      margin=dict(l=10, r=10, t=50, b=10),
                      legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0))
    return fig

def label_lines(fig, size=13, gap=17):
    """Name each line at its right end, in its own color, in place of a legend. Call it after
    house_style. Labels that would overlap are pushed apart by at least `gap` pixels."""
    lines = [t for t in fig.data if t.name and t.y is not None]
    if not lines:
        return fig
    ends = []
    for t in lines:
        s = pd.Series(list(t.y), index=list(t.x)).dropna()
        ends.append([s.iloc[-1], s.index[-1], t])
    ys = [v for t in lines for v in t.y if v is not None and v == v]
    lo, hi = (fig.layout.yaxis.range or (min(ys), max(ys)))
    m = fig.layout.margin
    px = ((fig.layout.height or 450) - (m.t or 0) - (m.b or 0)) / ((hi - lo) or 1) / 1.1
    ends.sort(key=lambda e: e[0])
    pos = [e[0] * px for e in ends]
    for i in range(1, len(pos)):                 # push up from the bottom
        pos[i] = max(pos[i], pos[i - 1] + gap)
    shift = (sum(e[0] * px for e in ends) - sum(pos)) / len(pos)
    for (y, x, t), p in zip(ends, pos):
        color = LABEL_COLOR.get(t.line.color, t.line.color or INK)
        fig.add_annotation(x=x, y=y, text=f"<b>{t.name}</b>", showarrow=False, xanchor="left",
                           xshift=6, yshift=p + shift - y * px, font=dict(size=size, color=color))
    room = max(len(t.name) for t in lines) * size * 0.56 + 14   # room in the margin for the labels
    fig.update_layout(showlegend=False, margin=dict(r=max(m.r or 0, room)))
    return fig

```
