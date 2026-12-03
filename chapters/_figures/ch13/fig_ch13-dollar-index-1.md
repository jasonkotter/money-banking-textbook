```{python}
usd = fred("DTWEXBGS").dropna()
# the five Worked Example episodes: start and end dates, from the episodes table
episodes = [("2008-07-15", "2009-03-03"), ("2014-07-01", "2016-12-28"), ("2020-03-06", "2020-03-23"),
            ("2021-06-01", "2022-09-26"), ("2025-01-13", "2025-06-30")]

fig = go.Figure()
fig.add_scatter(x=usd.index, y=usd, mode="lines", line=dict(color=TEAL, width=1.3), name="Broad dollar index",
                hovertemplate="%{x|%b %d, %Y}: %{y:.1f}<extra></extra>")
for n, (a, b) in enumerate(episodes, start=1):
    s = usd.loc[a:b]
    fig.add_scatter(x=s.index, y=s, mode="lines", line=dict(color=COPPER, width=2.6), showlegend=False,
                    hovertemplate=f"Episode {n}: %{{y:.1f}}<extra></extra>")
    fig.add_scatter(x=[s.index[0], s.index[-1]], y=[s.iloc[0], s.iloc[-1]], mode="markers+text",
                    text=[str(n), str(n)],
                    textposition=["middle right", "bottom center"] if n == 5 else ["bottom center", "top center"],
                    textfont=dict(size=12, color="#9A5B33"), marker=dict(color=COPPER, size=7),
                    showlegend=False, hoverinfo="skip")

lo, hi = usd.idxmin(), usd.idxmax()
fig.add_annotation(x=lo, y=usd[lo], text=f"low: {usd[lo]:.1f}, {lo:%b. %Y}", ax=0, ay=30, arrowcolor=GRAY,
                   font=dict(size=11))
fig.add_annotation(x=hi, y=usd[hi], text=f"high: {usd[hi]:.1f}, {hi:%b. %Y}", ax=-30, ay=-26, xanchor="right",
                   arrowcolor=GRAY, font=dict(size=11))

house_style(fig, 460)
fig.update_layout(showlegend=False, margin=dict(t=30))
fig.update_xaxes(range=[usd.index[0], usd.index[-1]])
fig.update_yaxes(title="Index, January 2006 = 100<br>(higher = stronger dollar)", range=[78, 138])
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. The dollar rises in panics and when U.S. rates outrun others'.** [The broad dollar index, since 2006]{.fig-sub} The dollar rose in the panics of 2008 and 2020 and when U.S.
rates outran others', and fell from its 2025 high for reasons still debated. The index is the dollar's value against
the currencies of U.S. trading partners, weighted by trade. Copper segments are the five moves of the Worked Example,
numbered at their start and end: (1) the global financial crisis, (2) policy divergence in 2014-2016, (3) the COVID
dash for cash, (4) the Fed's 2022 tightening, and (5) the 2025 decline. Source: Board of Governors H.10 via FRED
(DTWEXBGS).
:::
