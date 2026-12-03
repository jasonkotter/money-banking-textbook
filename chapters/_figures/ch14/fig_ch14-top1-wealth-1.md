```{python}
top1 = fred("WFRBST01134")
fig = go.Figure(go.Scatter(x=top1.index, y=top1, mode="lines", line=dict(color=TEAL, width=2.6), showlegend=False,
                           customdata=top1.index.quarter,
                           hovertemplate="%{x|%Y} Q%{customdata}: %{y:.1f}%<extra>Top 1% share</extra>"))
for d, side in [(top1.index[0], "left"), (top1.index[-1], "right")]:
    fig.add_scatter(x=[d], y=[top1[d]], mode="markers", marker=dict(color=TEAL, size=8), showlegend=False,
                    hoverinfo="skip")
    fig.add_annotation(x=d, y=top1[d], text=f"<b>{top1[d]:.1f}%</b><br>{d.year} Q{d.quarter}", showarrow=False,
                       xanchor=side, yanchor="bottom", yshift=8, font=dict(size=13, color=TEAL))
house_style(fig, 400)
fig.update_layout(hovermode="closest", margin=dict(t=20))
fig.update_yaxes(title="Share of household net worth", ticksuffix="%", range=[0, 40], dtick=10)
fig.update_xaxes(dtick="M60", tickformat="%Y")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. The top 1 percent's share of wealth has risen since 1989.** [The top 1% share of U.S. household wealth, since 1989]{.fig-sub} The top 1% of households held `{python} f"{top1.iloc[0]:.1f}%"` of U.S.
household wealth in `{python} f"{top1.index[0].year}"` and `{python} f"{top1.iloc[-1]:.1f}%"` in
`{python} f"{top1.index[-1].year}"`. Quarterly. Source: Federal Reserve Board, Distributional Financial
Accounts, via FRED (WFRBST01134).
:::
