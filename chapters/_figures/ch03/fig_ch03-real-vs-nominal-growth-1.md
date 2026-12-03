```{python}
def annualized(series_id):
    """Quarter-over-quarter growth compounded over four quarters, in percent."""
    s = fred(series_id)
    return ((s / s.shift(1)) ** 4 - 1) * 100

nom, real = annualized("GDP").loc["2000":], annualized("GDPC1").loc["2000":]
fig = go.Figure()
fig.add_scatter(x=nom.index, y=nom, name="Nominal GDP", line=dict(color=COPPER, width=2), hovertemplate="%{y:.1f}%")
fig.add_scatter(x=real.index, y=real, name="Real GDP", line=dict(color=TEAL, width=2), hovertemplate="%{y:.1f}%")
recession_bands(fig, "2000-01-01")
fig.add_hline(y=0, line=dict(color=GRAY, width=1))
house_style(fig, 460)
fig.update_layout(margin=dict(t=20, b=40), legend=dict(y=-0.3, yanchor="top"))
fig.update_yaxes(ticksuffix="%", title="Annualized quarterly growth", range=[-12, 14])
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Inflation opens a gap between nominal and real growth.** [Real and nominal GDP growth]{.fig-sub} Nominal GDP growth runs above real growth whenever prices
rise, and the gap widens in inflationary periods such as 2021-2022. The axis is cut at −12 and 14 percent so
ordinary quarters stay readable; the 2020 swings (about −28 to −29 percent in the second quarter and +35 to +40 percent in the third) run off
the chart; hover to see them.
Shaded bands are recessions. Source: FRED (GDP, GDPC1, USREC).
:::
