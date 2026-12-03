"""The book's Plotly chart templates for the dashboard and the video slides.

Importing this module registers two templates and makes "mb" the default:
  mb         the book and dashboard (14px type, 2.5px lines)
  mb_slides  the video slides at 1280x720 (24px type, 4px lines), sized to read on a phone
The chapters build the same "mb" template inline in chapters/_figures/_shared/_setup.md, so the
code students read there stands alone; keep the two in step, and keep the hex values in step
with _tokens.scss.
"""
import plotly.graph_objects as go
import plotly.io as pio

TEAL, COPPER, INDIGO, GOLD, PLUM, GREEN, BLUE, RED = (
    "#007C84", "#C07849", "#5C5FB8", "#B3860C", "#A0478A", "#3B9050", "#2F7FC8", "#C2453C")
# Colors carry meaning: TEAL is the main series, COPPER the one to notice, LIGHT (gray) the
# comparison or context series; the rest follow in this order for more categories.
INK, TEXT, INK2, MUTED, GRAY, LIGHT, RULE, LINE = (
    "#142022", "#1F2A2C", "#4A5557", "#637072", "#8A9496", "#A3ADB0", "#B5BDBF", "#E3E7E8")
CARD = "#FFFFFF"
SHADE = "#E9EDEE"   # recession bands and other background spans
FONT = "Source Sans 3, Segoe UI, sans-serif"
# Text-safe versions for labels written in a series' own color.
LABEL_COLOR = {TEAL: "#0E6268", COPPER: "#9A5B33", GOLD: "#8A6709", LIGHT: MUTED}


def make_template(size=14, line_width=2.5):
    """plotly_white with the book's type, palette, and quiet axes; `size` is the base font.
    White page, light horizontal gridlines, a dark zero line, no y-axis line or ticks."""
    t = go.layout.Template(pio.templates["plotly_white"])
    t.layout.update(
        font=dict(family=FONT, size=size, color=TEXT),
        colorway=[TEAL, COPPER, INDIGO, GOLD, PLUM, GREEN, BLUE, RED],
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        title=dict(font=dict(size=size + 1, color=INK), x=0, xanchor="left"),
        legend=dict(font=dict(color=INK2), bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=CARD, bordercolor=RULE, font=dict(family=FONT, color=INK)),
    )
    t.layout.annotationdefaults.update(font=dict(size=size - 1, color=INK2), arrowcolor=GRAY,
                                       arrowwidth=1, arrowhead=0)
    t.layout.xaxis.update(showgrid=False, showline=True, linecolor=RULE, ticks="outside", ticklen=4,
                          tickcolor=RULE, zeroline=True, zerolinecolor=TEXT, zerolinewidth=1,
                          tickfont=dict(color=INK2), title=dict(font=dict(color=INK2)),
                          rangeselector=dict(bgcolor="#F3F5F5", activecolor="#DDE3E4",
                                             font=dict(size=size - 2, color=INK2)))
    t.layout.yaxis.update(gridcolor=LINE, showline=False, ticks="", zeroline=True, zerolinecolor=TEXT,
                          zerolinewidth=1, tickfont=dict(color=INK2), title=dict(font=dict(color=INK2)))
    t.data.scatter = [go.Scatter(line=dict(width=line_width))]
    return t


def label_lines(fig, size=None, gap=None):
    """Name each line at its right end, in its own color, in place of a legend (the twin of the
    helper in _shared/_setup.md). Call it after the layout's height and margins are set. Labels
    that would overlap are pushed apart by at least `gap` pixels."""
    import pandas as pd
    base = fig.layout.font.size or (fig.layout.template.layout.font.size if fig.layout.template else None) or 14
    size = size or base
    gap = gap or size * 1.3
    lines = [t for t in fig.data if t.name and t.y is not None and t.mode != "markers"]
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
                           xshift=8, yshift=p + shift - y * px, font=dict(size=size, color=color))
    room = max(len(t.name) for t in lines) * size * 0.56 + 16   # room in the margin for the labels
    fig.update_layout(showlegend=False, margin=dict(r=max(m.r or 0, room)))
    return fig


pio.templates["mb"] = make_template()
pio.templates["mb_slides"] = make_template(size=24, line_width=4)
pio.templates.default = "mb"
