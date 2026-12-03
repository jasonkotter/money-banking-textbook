```{python}
start = "2021-01-01"
two, ten = fred("DGS2").dropna().loc[start:], fred("DGS10").dropna().loc[start:]
both = pd.concat([two, ten], axis=1).dropna()
ff = fred("DFEDTARU").dropna().loc[start:]
infl = yoy("CPIAUCSL").loc[start:]
fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1,
                    subplot_titles=("(a) 2-year and 10-year Treasury yields (shaded: inverted)",
                                    "(b) Fed funds target and CPI inflation"))
# shade inverted stretches
inv = both["DGS2"] > both["DGS10"]
runs = (inv != inv.shift()).cumsum()
for _, g in both[inv].groupby(runs[inv]):
    fig.add_vrect(x0=g.index[0], x1=g.index[-1], fillcolor=COPPER, opacity=0.15, line_width=0, row=1, col=1)
fig.add_scatter(x=both.index, y=both["DGS2"], name="2-year Treasury", line=dict(color=COPPER, width=1.8),
                hovertemplate="%{y:.2f}%", row=1, col=1)
fig.add_scatter(x=both.index, y=both["DGS10"], name="10-year Treasury", line=dict(color=TEAL, width=1.8),
                hovertemplate="%{y:.2f}%", row=1, col=1)
fig.add_scatter(x=ff.index, y=ff, name="Fed funds target, top", line=dict(color=INK, width=2, shape="hv"),
                hovertemplate="%{y:.2f}%", row=2, col=1)
fig.add_scatter(x=infl.index, y=infl, name="CPI inflation, year over year", line=dict(color=INDIGO, width=2),
                hovertemplate="%{y:.1f}%", row=2, col=1)
for d, txt in [("2024-09-18", "Sept 18, 2024: first cut"), ("2026-09-17", "Sept 2026: increase")]:
    fig.add_vline(x=pd.Timestamp(d).timestamp() * 1000, line=dict(color=BLUE, width=1.2, dash="dot"))
    fig.add_annotation(x=d, y=0.98, yref="y domain", text=txt, showarrow=False, yanchor="top", xshift=-3,
                       xanchor="right", bgcolor="rgba(255,255,255,0.85)", font=dict(size=11, color=BLUE))
house_style(fig, 620)
fig.update_layout(margin=dict(t=60, b=40), legend=dict(y=-0.06, yanchor="top"))
fig.update_yaxes(ticksuffix="%")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. In 2022, short yields followed the Fed up while long yields lagged.** [The 2022–2024 inversion]{.fig-sub} The curve inverted because two-year yields followed the Fed's rate increases
up while ten-year yields rose far less. October 2025 CPI is missing and shows as a break. Source: FRED (DGS2, DGS10,
DFEDTARU, CPIAUCSL).
:::
