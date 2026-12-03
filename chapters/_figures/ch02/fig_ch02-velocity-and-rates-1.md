```{python}
v = fred("M2V").loc["2015":]
ff = fred("FEDFUNDS").resample("QS").mean().loc["2015":v.index[-1]]   # monthly -> quarterly average

fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.12,
                    subplot_titles=("Velocity of M2 (nominal GDP ÷ M2)", "Federal funds rate, %"))
fig.for_each_annotation(lambda a: a.update(x=0, xanchor="left", font=dict(size=13, color=INK)))  # panel titles
fig.add_scatter(x=v.index, y=v, mode="lines", line=dict(color=TEAL, width=2.5), name="M2 velocity",
                hovertemplate="%{x|%Y Q%q}: %{y:.2f}<extra></extra>", row=1, col=1)
fig.add_scatter(x=ff.index, y=ff, mode="lines", line=dict(color=COPPER, width=2.5), name="Federal funds rate",
                hovertemplate="%{x|%Y Q%q}: %{y:.2f}%<extra></extra>", row=2, col=1)
for row in (1, 2):
    recession_bands(fig, "2015", row=row, col=1)
for d, ax, ay in [("2020-04-01", 40, 25), ("2023-10-01", 45, 30)]:
    fig.add_annotation(x=d, y=v[d], text=f"{pd.Timestamp(d).year} Q{pd.Timestamp(d).quarter}: {v[d]:.2f}",
                       ax=ax, ay=ay, row=1, col=1)
d = "2023-10-01"
fig.add_annotation(x=d, y=ff[d], text=f"{ff[d]:.2f}%", ax=30, ay=-20, row=2, col=1)
house_style(fig, 500)
fig.update_layout(showlegend=False, hovermode="x unified", margin=dict(t=30))
fig.update_yaxes(ticksuffix="%", rangemode="tozero", row=2, col=1)
fig.update_xaxes(range=["2015-01-01", v.index[-1] + pd.DateOffset(months=3)])
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Velocity follows the cost of holding money.** [M2 velocity and the federal funds rate,
quarterly]{.fig-sub} Velocity fell when interest rates fell to zero in 2020 and rose as rates climbed in 2022 and
2023, because holding money costs more when other assets pay more. The federal funds rate is averaged over each
quarter. Shading marks the 2020 recession. Source: Federal Reserve Bank of St. Louis and Board of Governors via
FRED (M2V, FEDFUNDS); NBER (USREC).
:::
