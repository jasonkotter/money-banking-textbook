```{python}
import numpy as np
tenors = [("DGS1MO", "1m", 1 / 12), ("DGS3MO", "3m", 0.25), ("DGS6MO", "6m", 0.5), ("DGS1", "1y", 1),
          ("DGS2", "2y", 2), ("DGS5", "5y", 5), ("DGS10", "10y", 10), ("DGS20", "20y", 20), ("DGS30", "30y", 30)]
inverted = pd.Timestamp("2023-07-03")
latest = min(fred(sid).dropna().index[-1] for sid, _, _ in tenors)   # latest day with every maturity
curve = {}
fig = go.Figure()
for t, color, width in [(inverted, GRAY, 2), (latest, TEAL, 3)]:
    y = [fred(sid).loc[t] for sid, _, _ in tenors]
    curve[t] = y[6] - y[4]   # 10-year minus 2-year
    x = [m for _, _, m in tenors]
    fig.add_scatter(x=x, y=y, mode="lines+markers", name=f"{t:%B} {t.day}, {t.year}",
                    line=dict(color=color, width=width), marker=dict(size=[6, 6, 6, 6, 12, 6, 12, 6, 6], color=color),
                    customdata=[lab for _, lab, _ in tenors], hovertemplate="%{customdata}: %{y:.2f}%<extra></extra>")
    if t == inverted:
        two, ten = y[4], y[6]
        fig.add_annotation(x=0.02, y=0.02, xref="paper", yref="paper", xanchor="left", yanchor="bottom", showarrow=False,
                           text=f"July 3, 2023: 10-year minus 2-year = {ten - two:+.2f} points", font=dict(size=12, color=INK))
house_style(fig, 440)
fig.update_layout(hovermode="closest", margin=dict(t=60))
fig.update_xaxes(type="log", tickvals=[m for _, _, m in tenors], ticktext=[lab for _, lab, _ in tenors],
                 title="Maturity (log scale)")
fig.update_yaxes(ticksuffix="%", title="Treasury yield")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. An inverted curve flips the usual upward slope.** [The yield curve, normal and inverted]{.fig-sub} In July 2023 the 2-year Treasury yielded `{python} f"{-curve[inverted]:.2f}"` percentage
points more than the 10-year. On `{python} f"{latest:%B} {latest.day}, {latest.year}"`, the 10-year yielded
`{python} f"{abs(curve[latest]):.2f} percentage points {'more' if curve[latest] > 0 else 'less'}"` than the 2-year. Larger markers are the 2-year
and 10-year yields. Source: Treasury constant-maturity yields via FRED (DGS1MO through DGS30).
:::
