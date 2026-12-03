```{python}
total = fred("WALCL").loc["2003-01-01":] / 1e6          # millions -> trillions
tsy = fred("TREAST").reindex(total.index) / 1e6
mbs = fred("WSHOMCB").reindex(total.index) / 1e6
other = total - tsy - mbs                                 # emergency facilities, repos, swaps, and other assets
loans = fred("WLCFLL").reindex(total.index) / 1e3        # millions -> billions
primary = fred("WLCFLPCL").reindex(total.index) / 1e3

fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.68, 0.32], vertical_spacing=0.07,
                    subplot_titles=("(a) Total assets, trillions of dollars", "(b) Loans, billions of dollars"))
for s, name, color in [(tsy, "Treasury securities", TEAL), (mbs, "Mortgage-backed securities", INDIGO),
                       (other, "Emergency facilities and other", COPPER)]:
    fig.add_scatter(x=s.index, y=s, name=name, stackgroup="assets", mode="lines", line=dict(width=0.5, color=color),
                    fillcolor=color, hovertemplate="%{y:.2f}T<extra>" + name + "</extra>", row=1, col=1)
fig.add_scatter(x=loans.index, y=loans, name="All loans", mode="lines", line=dict(color=INK, width=1.6),
                hovertemplate="%{y:,.0f}B<extra>All loans</extra>", row=2, col=1)
fig.add_scatter(x=primary.index, y=primary, name="Primary credit (discount window)", mode="lines",
                line=dict(color=PLUM, width=1.6), hovertemplate="%{y:,.0f}B<extra>Primary credit</extra>",
                row=2, col=1)

lend_peak = other.loc["2008":"2009"].idxmax()
notes = [(lend_peak, total[lend_peak], f"Late-2008 lending peak<br>{other[lend_peak]:.1f}T of emergency and other"),
         (pd.Timestamp("2014-10-29"), total["2014-10-29"], f"Oct. 2014: {total['2014-10-29']:.2f}T"),
         (total.idxmax(), total.max(), f"Apr. 2022 peak: {total.max():.2f}T"),
         (total.index[-1], total.iloc[-1], f"{total.index[-1]:%b. %Y}: {total.iloc[-1]:.2f}T")]
for i, (x, yv, text) in enumerate(notes):
    last = i == len(notes) - 1   # right edge: keep the label inside the plot
    fig.add_annotation(x=x, y=yv, text=text, showarrow=True, arrowhead=0, ax=-8 if last else 0, ay=-34,
                       xanchor="right" if last else "center", font=dict(size=12), row=1, col=1)
for yr, ay in [("2008", -20), ("2020", -20), ("2023", -20)]:
    d = loans.loc[yr].idxmax()
    fig.add_annotation(x=d, y=loans[d], text=f"{loans[d]:,.0f}B", showarrow=True, arrowhead=0, ax=22, ay=ay,
                       font=dict(size=11), row=2, col=1)
d = primary.loc["2023"].idxmax()
fig.add_annotation(x=d, y=primary[d], text=f"primary<br>credit {primary[d]:,.0f}B", showarrow=True, arrowhead=0,
                   ax=40, ay=0, font=dict(size=11, color=PLUM), xanchor="left", row=2, col=1)
recession_bands(fig, "2003-01-01", row="all", col=1)
house_style(fig, 620)
fig.update_layout(margin=dict(t=40, b=10), legend=dict(y=-0.06, yanchor="top", entrywidth=0.5, entrywidthmode="fraction"))
fig.update_yaxes(tickprefix="$", ticksuffix="T", rangemode="tozero", range=[0, 10.2], row=1, col=1)
fig.update_yaxes(tickprefix="$", ticksuffix="B", rangemode="tozero", range=[0, 520], row=2, col=1)
fig.update_xaxes(range=["2003-01-01", "2026-12-31"])
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Two crises multiplied the Fed's balance sheet.** [The Fed's balance sheet, since 2003]{.fig-sub} The balance sheet grew from under \$1 trillion in 2007 to
\$9.0 trillion in 2022, almost all of it Treasuries and mortgage-backed securities bought in response to two crises.
"Emergency facilities and other" is total assets less the two securities lines; it includes repurchase agreements and
central bank liquidity swaps. Panel (b) is on its own scale. Shaded bands are recessions. Source: Board of Governors
H.4.1 via FRED (WALCL, TREAST, WSHOMCB, WLCFLL, WLCFLPCL).
:::
