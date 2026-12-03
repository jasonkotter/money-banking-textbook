```{python}
A = "2007-12-01"
swaps = fred("SWPT").loc[A:].dropna() / 1e3                  # millions -> billions
usd = fred("DTWEXBGS").loc[A:].dropna()
usd = usd.resample("W-WED").last().loc[A:]                   # weekly, on the same Wednesdays as the H.4.1

fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.09,
                    subplot_titles=("Swap lines outstanding ($ billions)", "Broad dollar index"))
fig.add_scatter(x=swaps.index, y=swaps, mode="lines", line=dict(color=TEAL, width=2), fill="tozeroy",
                fillcolor="rgba(0,124,132,0.15)", showlegend=False,
                hovertemplate="%{x|%b %d, %Y}: %{y:,.0f} billion<extra>Swaps</extra>", row=1, col=1)
fig.add_scatter(x=usd.index, y=usd, mode="lines", line=dict(color=COPPER, width=2), showlegend=False,
                hovertemplate="%{x|%b %d, %Y}: %{y:.1f}<extra>Dollar</extra>", row=2, col=1)

marks = ["2008-12-17", "2009-03-03", "2020-03-19", "2020-03-23"]
for r in (1, 2):
    for d in marks:
        fig.add_vline(x=d, line=dict(color=GRAY, dash="dot", width=1), row=r, col=1)

for d, ax in ((swaps.loc[:"2009"].idxmax(), 40), (swaps.loc["2020"].idxmax(), -40)):
    fig.add_annotation(x=d, y=swaps[d], text=f"{swaps[d]:,.0f} billion, {d:%b. %d, %Y}", ax=ax, ay=-4,
                       xanchor="left" if ax > 0 else "right", arrowcolor=GRAY, font=dict(size=11), row=1, col=1)
daily = fred("DTWEXBGS").dropna()
for d, label, ax in [("2009-03-03", "Mar. 3, 2009", 40), ("2020-03-23", "Mar. 23, 2020", -40)]:
    fig.add_annotation(x=d, y=daily[d], text=f"{label}: {daily[d]:.1f}", ax=ax, ay=-22,
                       xanchor="left" if ax > 0 else "right",
                       arrowcolor=GRAY, font=dict(size=11), row=2, col=1)

house_style(fig, 600)
fig.update_layout(margin=dict(t=50))
fig.update_xaxes(range=[A, swaps.index[-1]])
fig.update_yaxes(range=[0, 680], row=1, col=1)
fig.update_yaxes(range=[78, 138], row=2, col=1)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Swap-line lending spiked in the panics of 2008 and 2020.** [Dollars lent abroad through swap lines, since 2007]{.fig-sub} Swap lending peaked in December 2008 and May
2020; the dollar reversed quickly in 2020 but kept rising until March 2009. The top panel is central bank liquidity
swaps on the Fed's balance sheet each Wednesday; the bottom is the broad dollar index on the same Wednesdays, with the
two daily peaks labeled. Dotted lines mark December 17, 2008, March 3, 2009, March 19, 2020 (lines opened with nine
more central banks), and March 23, 2020. Source: Board of Governors H.4.1 and H.10 via FRED (SWPT, DTWEXBGS).
:::
