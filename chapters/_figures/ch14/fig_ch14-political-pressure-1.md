```{python}
infl = yoy("CPIAUCNS")                        # 12-month change, matched by date
ff = fred("FEDFUNDS")
real = (ff - infl).dropna()

def ms(d):
    return pd.Timestamp(d).timestamp() * 1000   # date -> Plotly's axis units, for vertical lines

def label(x, y, text, row, col, side="left", color=INK, size=11, **kw):
    """Text beside a vertical line; y is a fraction of the panel's height."""
    fig.add_annotation(x=x, y=y, yref="y domain", text=text,
                       showarrow=False, xanchor=side, xshift=4 if side == "left" else -4, align=side,
                       font=dict(size=size, color=color), bgcolor="rgba(255,255,255,0.85)", row=row, col=col, **kw)

fig = make_subplots(rows=3, cols=1, row_heights=[0.27, 0.27, 0.46], vertical_spacing=0.08,
                    subplot_titles=("(a) Truman, 1949-1953", "(b) Johnson, 1964-1968", "(c) Nixon and after, 1970-1982"))
for (a, b), (r, c) in [(("1949-01", "1953-12"), (1, 1)), (("1964-01", "1968-12"), (2, 1))]:
    s = infl.loc[a:b]
    fig.add_scatter(x=s.index, y=s, mode="lines", line=dict(color=TEAL, width=2.2), showlegend=False,
                    hovertemplate="%{x|%b %Y}: %{y:.1f}%<extra>CPI inflation</extra>", row=r, col=c)
    fig.add_hline(y=0, line=dict(color=INK, width=1), row=r, col=c)

# (a) the January 31, 1951 meeting and the March 1951 Accord, labeled in the headroom above the data
fig.add_vline(x=ms("1951-01-31"), line=dict(color=INK, width=1, dash="dot"), row=1, col=1)
fig.add_vline(x=ms("1951-03-04"), line=dict(color=INK, width=1, dash="dot"), row=1, col=1)
label("1951-01-31", 0.99, "Jan. 31: Truman<br>meets the FOMC", 1, 1, side="right", yanchor="top")
label("1951-03-04", 0.99, "Mar. 1951:<br>the Accord", 1, 1, yanchor="top")
for d, dy in [("1949-07-01", -12), ("1951-02-01", -12)]:
    fig.add_annotation(x=d, y=infl[d], text=f"{infl[d]:.1f}%", showarrow=False, yshift=dy,
                       xshift=0 if d < "1950" else -26, font=dict(size=12, color=TEAL), row=1, col=1)

# (b) the December 1965 discount-rate increase, and inflation a year later
fig.add_vline(x=ms("1965-12-01"), line=dict(color=INK, width=1, dash="dot"), row=2, col=1)
label("1965-12-01", 0.99, "Dec. 1965: discount<br>rate raised, 4-3", 2, 1, side="right", yanchor="top")
for d, dx, dy in [("1965-12-01", 22, -10), ("1966-10-01", 0, 12)]:
    fig.add_annotation(x=d, y=infl[d], text=f"{infl[d]:.1f}%", showarrow=False, xshift=dx, yshift=dy,
                       font=dict(size=12, color=TEAL), row=2, col=1)

# (c) CPI inflation, the nominal and real federal funds rate
a, b = "1970-01", "1982-12"
fig.add_vrect(x0="1971-08-01", x1="1972-02-01", fillcolor=COPPER, opacity=0.15, line_width=0, layer="below",
              row=3, col=1)
fig.add_scatter(x=ff.loc[a:b].index, y=ff.loc[a:b], mode="lines", line=dict(color=GRAY, width=1.4),
                name="Federal funds rate", hovertemplate="%{y:.1f}%<extra>Fed funds</extra>", row=3, col=1)
fig.add_scatter(x=infl.loc[a:b].index, y=infl.loc[a:b], mode="lines", line=dict(color=TEAL, width=2.2),
                name="CPI inflation", hovertemplate="%{y:.1f}%<extra>CPI inflation</extra>", row=3, col=1)
fig.add_scatter(x=real.loc[a:b].index, y=real.loc[a:b], mode="lines", line=dict(color=COPPER, width=2),
                name="Real funds rate", hovertemplate="%{y:.1f}%<extra>Real rate</extra>", row=3, col=1)
fig.add_hline(y=0, line=dict(color=INK, width=1), row=3, col=1)
for d, txt, y in [("1971-08-15", "Price controls, Aug. 1971", 0.99), ("1972-11-07", "Election, Nov. 1972", 0.91),
                  ("1973-10-17", "Oil embargo, Oct. 1973", 0.83)]:
    fig.add_vline(x=ms(d), line=dict(color=INK, width=1, dash="dot"), row=3, col=1)
    label(d, y, txt, 3, 1, yanchor="top")
label("1970-01-15", 0.06, f"Shaded: the Fed cuts, {ff['1971-08-01']:.1f}%<br>to {ff['1972-02-01']:.1f}%, "
      "Aug. 1971-Feb. 1972", 3, 1, color="#9A5B33", yanchor="bottom")
p = infl.loc[a:b].idxmax()
fig.add_annotation(x=p, y=infl[p], text=f"{infl[p]:.1f}%, {p:%b %Y}", showarrow=True, arrowhead=0, ax=-90, ay=0,
                   xanchor="right", font=dict(size=12, color=TEAL), bgcolor="rgba(255,255,255,0.85)", row=3, col=1)
q = ff.loc[a:b].idxmax()
fig.add_annotation(x=q, y=ff[q], text=f"{ff[q]:.1f}%, {q:%b %Y}", showarrow=True, arrowhead=0, ax=-8, ay=-24,
                   xanchor="right", font=dict(size=12, color="#687070"), bgcolor="rgba(255,255,255,0.85)",
                   row=3, col=1)

house_style(fig, 900)
fig.update_layout(margin=dict(t=40, b=10), legend=dict(y=-0.05, yanchor="top", entrywidth=170))
fig.update_yaxes(ticksuffix="%")
for row, (a, b, top, dt) in enumerate([("1949-01-01", "1953-12-31", 12.8, "M12"), ("1964-01-01", "1968-12-31", 4.9, "M12"),
                                       ("1970-01-01", "1982-12-31", 23, "M24")], start=1):
    fig.update_xaxes(range=[a, b], dtick=dt, tickformat="%Y", row=row, col=1)   # fixed: labels must not widen the range
    fig.update_yaxes(range=[{1: -4, 2: 0, 3: -6.5}[row], top], row=row, col=1)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. When the Fed gave way in 1971–72, inflation followed.** [Three presidents, three confrontations]{.fig-sub} Truman and Johnson pressed for low rates as inflation
rose and the Fed held firm; after the Fed cut in 1971-72 (shaded), real rates stayed low or negative and inflation
reached 14.8% in 1980. Inflation is the 12-month change in the consumer price index; the real funds rate is the
federal funds rate minus inflation. Source: BLS via FRED (CPIAUCNS); Board of Governors via FRED (FEDFUNDS).
:::
