```{python}
jp = fred("FPCPITOTLZGJPN").loc["1985":"2025"]
jp.index = jp.index.year
trap = jp.loc[1995:2021]
fig = go.Figure(go.Bar(x=jp.index, y=jp, marker_color=[COPPER if v < 0 else TEAL for v in jp],
                       hovertemplate="%{x}: %{y:.2f}%<extra></extra>", showlegend=False))
fig.add_hline(y=0, line=dict(color=INK, width=1))
# bracket over 1995-2021
top = 3.6
fig.add_shape(type="path", path=f"M 1994.6 {top - 0.3} L 1994.6 {top} L 2021.4 {top} L 2021.4 {top - 0.3}",
              line=dict(color=INK, width=1.2))
fig.add_annotation(x=2008, y=top, yanchor="bottom", showarrow=False, font=dict(size=13),
                   text=f"1995-2021: {(trap < 0).sum()} of {len(trap)} years negative, average {trap.mean():.2f}%")
house_style(fig, 420)
fig.update_layout(hovermode="closest", margin=dict(t=30), bargap=0.15)
fig.update_xaxes(dtick=5)
fig.update_yaxes(ticksuffix="%", range=[-1.7, 4.4], dtick=1)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Japan's prices fell in most years from 1995 to 2021.** [Inflation in Japan, 1985–2025]{.fig-sub} Japan's consumer prices fell in 15 of
the 27 years from 1995 to 2021, and the declines were almost all under 1%. Copper bars are years of falling prices.
Source: World Bank via FRED (FPCPITOTLZGJPN).
:::
