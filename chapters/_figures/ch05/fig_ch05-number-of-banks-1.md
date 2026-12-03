```{python}
# Commercial banks only, in both series: Weber (2006) to 1861, Census to 1933, FDIC after
counts = pd.read_csv(HISTORY / "bank_counts_long_run.csv").set_index("year")["commercial_banks"]
fails = pd.read_csv(HISTORY / "bank_failures_long_run.csv").set_index("year")["commercial_failures"]
counts = counts.reindex(range(counts.index.min(), counts.index.max() + 1))   # gaps plot as breaks

fig = make_subplots(specs=[[{"secondary_y": True}]])
fig.add_bar(x=fails.index, y=fails, name="Failures (right axis)", marker_color=LIGHT,
            hovertemplate="%{x}: %{y:,} failed<extra></extra>", secondary_y=True)
fig.add_scatter(x=counts.index, y=counts, name="Commercial banks (left axis)", mode="lines",
                line=dict(color=TEAL, width=2.5), connectgaps=False,
                hovertemplate="%{x}: %{y:,} banks<extra></extra>", secondary_y=False)
for x, label in [(1863, "National Bank Act"), (1934, "FDIC"), (1994, "Riegle-Neal")]:
    fig.add_vline(x=x, line=dict(color=GRAY, dash="dot", width=1))
    fig.add_annotation(x=x, y=1, yref="paper", text=label, showarrow=False, xanchor="right",
                       textangle=-90, yanchor="top", font=dict(size=11, color=GRAY))
fig.add_annotation(x=1921, y=counts[1921], text=f"1921: {counts[1921]:,.0f}", ax=-45, ay=-15,
                   arrowcolor=GRAY, font=dict(size=12, color=INK))
fig.add_annotation(x=2025, y=counts[2025], text=f"2025: {counts[2025]:,.0f}", ax=-10, ay=-30,
                   arrowcolor=GRAY, font=dict(size=12, color=INK))
house_style(fig, 460)
fig.update_layout(bargap=0, hovermode="x unified", margin=dict(t=60))
fig.update_yaxes(title="Commercial banks", rangemode="tozero", secondary_y=False)
fig.update_yaxes(title="Failures per year", range=[0, 9000], tickvals=[0, 1000, 2000, 3000, 4000],
                 showgrid=False, secondary_y=True)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. The U.S. has lost three-quarters of its banks since the mid-1980s, mostly to mergers.** [Number of U.S. commercial banks, since 1783]{.fig-sub} The count rose to a peak above 30,000 in 1921,
fell by more than half through the bank failures of the 1920s and early 1930s, held near 14,000 for half a century,
and has fallen by roughly three-quarters since the mid-1980s, mostly through mergers rather than failures. The line
counts commercial banks (national, state, and private; not savings banks or thrifts): state banks on January 1 through
1861 (Weber), June 30 from 1864 to 1933 (Census), and December 31 after (FDIC). Breaks in the line are years with no
count on this basis, and Census coverage widens in 1896. Bars are state-bank failures through 1860 (Weber), suspensions
from 1864 to 1933 (Census), and FDIC-insured commercial-bank failures and assistance transactions after. Source: Warren
E. Weber, "Early State Banks in the United States," *Journal of Economic History* 66 (2006), Table 2, and his listing of
state banks (Federal Reserve Bank of Minneapolis research database); U.S. Bureau of the Census, *Historical Statistics of the
United States, Colonial Times to 1970*, series X 580, X 687, X 741-745; FDIC, BankFind Suite summary and failures,
accessed 2026-10-22. Built from `site/data/history/`.
:::
