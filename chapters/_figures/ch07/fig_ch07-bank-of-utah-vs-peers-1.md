```{python}
ratios = [("NCLNLSR", "(a) Delinquency ratio"), ("LNATRESR", "(b) Loan loss reserve ratio"),
          ("ROA", "(c) Return on assets (ROA)"), ("ROE", "(d) Return on equity (ROE)")]
target, bandm = bank(TARGET), band()
peer_median = pd.concat({c: bank(c)[[r for r, _ in ratios]] for c in PEERS}).groupby(level=1).median()
fig = make_subplots(rows=2, cols=2, shared_xaxes=True, vertical_spacing=0.14, horizontal_spacing=0.08,
                    subplot_titles=[t for _, t in ratios])
for i, (r, _) in enumerate(ratios):
    row, col = i // 2 + 1, i % 2 + 1
    for s, name, color, dash in [(target[r], "Bank of Utah", TEAL, "solid"),
                                 (peer_median[r], "Hand-built peer median", COPPER, "solid"),
                                 (bandm[f"{r}_median"], "Size-band median (&#36;3–10B)", GRAY, "dash")]:
        fig.add_scatter(x=s.index, y=s, name=name, legendgroup=name, showlegend=(i == 0),
                        line=dict(color=color, width=2, dash=dash), hovertemplate="%{y:.2f}%",
                        row=row, col=col)
    fig.update_yaxes(ticksuffix="%", row=row, col=col)
house_style(fig, 600)
fig.update_layout(margin=dict(t=40, b=40), legend=dict(y=-0.07, yanchor="top"))
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Bank of Utah grew less profitable while its loans stayed sound.** [Bank of Utah against its peers, since 2019]{.fig-sub} Bank of Utah's profitability fell as it grew, while
its delinquencies stayed below those of the median bank in its size band. ROA and ROE are annualized
year-to-date values. Size-band membership is recalculated each quarter (142 banks in 2019, 236 in 2026); Bank
of Utah joined the band in 2024. Source: FDIC BankFind call reports, quarterly since December 2019.
:::
