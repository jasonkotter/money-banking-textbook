```{python}
import numpy as np
years = np.arange(10)
path = 3.5 + 1.5 * np.exp(-0.35 * years)          # expected 1-year rate in each future year (illustrative)
avg = np.cumsum(path) / (years + 1)               # n-year yield ≈ average expected short rate over n years
fig = make_subplots(rows=1, cols=2, horizontal_spacing=0.12,
                    subplot_titles=("(a) Expected 1-year rates", "(b) Implied yield curve"))
fig.add_bar(x=years + 1, y=path, marker_color=LIGHT, name="Expected 1-year rate",
            hovertemplate="Year %{x}: %{y:.2f}%<extra></extra>", row=1, col=1)
for n, color in [(2, COPPER), (10, TEAL)]:
    fig.add_scatter(x=[0.5, n + 0.5], y=[avg[n - 1]] * 2, mode="lines", line=dict(color=color, width=3),
                    name=f"{n}-year average: {avg[n - 1]:.2f}%", hoverinfo="skip", row=1, col=1)
fig.add_scatter(x=years + 1, y=avg, mode="lines+markers", line=dict(color=INK, width=2), name="Yield curve",
                marker=dict(size=[6, 12, 6, 6, 6, 6, 6, 6, 6, 12],
                            color=[INK, COPPER, INK, INK, INK, INK, INK, INK, INK, TEAL]),
                hovertemplate="%{x}-year yield: %{y:.2f}%<extra></extra>", showlegend=False, row=1, col=2)
house_style(fig, 420)
fig.update_layout(hovermode="closest", margin=dict(t=40, b=40), legend=dict(y=-0.15, yanchor="top"))
fig.update_xaxes(title="Years from now", dtick=1, row=1, col=1)
fig.update_xaxes(title="Maturity (years)", dtick=1, row=1, col=2)
fig.update_yaxes(ticksuffix="%", range=[3, 5.2])
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Expected rate cuts invert the yield curve.** When short rates are expected to fall, the average
expected rate over ten years is lower than over two, and the curve inverts. Illustrative values chosen to echo July
2023; the term premium is ignored.
:::
