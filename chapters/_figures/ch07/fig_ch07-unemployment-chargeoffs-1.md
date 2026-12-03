```{python}
start = "1985-01-01"
ur = monthly(fred("UNRATE")).loc[start:]
dq, co = fred("DRALACBN").loc[start:], fred("CORALACBS").loc[start:]   # quarterly, dated the quarter's first month
fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08,
                    subplot_titles=("(a) Unemployment rate", "(b) All loans at U.S. commercial banks"))
fig.add_scatter(x=ur.index, y=ur, name="Unemployment rate", line=dict(color=INK, width=2),
                hovertemplate="%{y:.1f}%", row=1, col=1)
fig.add_scatter(x=dq.index, y=dq, name="Delinquency rate (30+ days)", line=dict(color=TEAL, width=2),
                hovertemplate="%{y:.2f}%", row=2, col=1)
fig.add_scatter(x=co.index, y=co, name="Net charge-off rate", line=dict(color=COPPER, width=2),
                hovertemplate="%{y:.2f}%", row=2, col=1)
recession_bands(fig, start, row="all", col=1)
house_style(fig, 600)
fig.update_layout(margin=dict(t=40, b=40), legend=dict(y=-0.06, yanchor="top"))
fig.update_yaxes(ticksuffix="%", rangemode="tozero")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Bank losses rose ahead of unemployment in 2007 but barely moved in 2020.** [Unemployment and bank losses]{.fig-sub} Bank delinquencies and charge-offs began rising before
unemployment in 2007 and peaked after it, but barely moved in 2020. The delinquency rate includes loans 30 or more
days past due. Shaded bands are recessions. Source: BLS and Board of Governors via FRED (UNRATE, DRALACBN,
CORALACBS, USREC), accessed 2026-10-19.
:::
