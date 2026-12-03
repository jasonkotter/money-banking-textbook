```{python}
nber, cpi = fred("M04051USM324NNBR"), fred("CPIAUCNS")
nber_chg = nber.groupby(nber.index.year).mean().pct_change() * 100   # change in the annual average
cpi_chg = cpi.groupby(cpi.index.year).mean().pct_change() * 100      # 2025 averages 11 months (no October)

infl = pd.concat([nber_chg.loc[1870:1913], cpi_chg.loc[1914:2025]])  # 1870 is measured from 1869
before, after, since46 = infl.loc[:1913], infl.loc[1914:], infl.loc[1946:]
overlap = nber_chg.loc[1914:1938]

fig = go.Figure()
fig.add_vrect(x0=1913.5, x1=1946.5, fillcolor="#CEC7B7", opacity=0.18, line_width=0, layer="below")
fig.add_bar(x=infl.index, y=infl, marker_color=[COPPER if v < 0 else TEAL for v in infl], showlegend=False,
            customdata=["NBER general price level" if y <= 1913 else "CPI" for y in infl.index],
            hovertemplate="%{x}: %{y:.1f}%<extra>%{customdata}</extra>")
fig.add_scatter(x=overlap.index, y=overlap, mode="lines", line=dict(color=GRAY, width=1.2),
                name="NBER index, 1914-1938",
                hovertemplate="%{x}: %{y:.1f}%<extra>NBER index</extra>")
fig.add_hline(y=0, line=dict(color=INK, width=1))
fig.add_vline(x=1913.5, line=dict(color=INK, width=1.4))

for x, txt in [(1891.5, "<b>Before the Fed</b>"), (1975, "<b>After the Fed</b>")]:
    fig.add_annotation(x=x, y=1, yref="y domain", text=txt, showarrow=False, yanchor="bottom", yshift=2,
                       font=dict(size=13))
fig.add_annotation(x=1891.5, y=0.03, yref="y domain", showarrow=False, yanchor="bottom", font=dict(size=11),
                   text=f"prices fell in<br>{(before < 0).sum()} of {len(before)} years", bgcolor="rgba(255,255,255,0.85)")
fig.add_annotation(x=1985, y=0.03, yref="y domain", showarrow=False, yanchor="bottom", font=dict(size=11),
                   text=f"prices fell in {(after < 0).sum()} of {len(after)}<br>years; {(since46 < 0).sum()} since 1946",
                   bgcolor="rgba(255,255,255,0.85)")

house_style(fig, 460)
fig.update_layout(hovermode="closest", bargap=0.1, margin=dict(t=44), legend=dict(y=-0.12, yanchor="top", entrywidth=220))
fig.update_xaxes(dtick=25, range=[1868.5, 2026.5])
fig.update_yaxes(ticksuffix="%")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Before the Fed, prices often fell; since 1946, they almost never have.** [Prices before and after the Fed, 1870–2025]{.fig-sub} Prices fell in almost half the years before 1913 and
in only three years since 1946. Bars are the annual change in the annual-average price level; copper bars are years
of falling prices. Shaded: 1914-1946, when wartime and Depression years dominate the
scale. Through 1913 the index is the NBER general price level, a mostly wholesale index (1870 is measured
from 1869); from 1914 it is the consumer price index. The two agree closely over 1914-1938 (correlation 0.93; gray
line). The 2025 average covers 11 months, since October 2025 is missing. Source: NBER Macrohistory Database via FRED
(M04051USM324NNBR); BLS via FRED (CPIAUCNS).
:::
