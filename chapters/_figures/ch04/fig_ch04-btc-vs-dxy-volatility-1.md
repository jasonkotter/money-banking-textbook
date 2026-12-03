```{python}
start, end = "2021-10-12", "2026-10-09"
dollar = fred("DTWEXBGS").dropna().loc[start:end]
btc = fred("CBBTCUSD").dropna().reindex(dollar.index).dropna()   # bitcoin trades every day; keep the dollar's days
dollar = dollar.reindex(btc.index)
chg = pd.DataFrame({"Bitcoin": btc.pct_change() * 100, "Dollar": dollar.pct_change() * 100}).dropna()
vol = chg.rolling(30).std()
ratio = chg["Bitcoin"].std() / chg["Dollar"].std()   # about 10 over this window

fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1, row_heights=[0.6, 0.4],
                    subplot_titles=("(a) Daily percent change", "(b) Rolling 30-trading-day standard deviation"))
for col, color in [("Bitcoin", COPPER), ("Dollar", TEAL)]:
    name = "Bitcoin (Coinbase)" if col == "Bitcoin" else "Dollar (broad index)"
    fig.add_scatter(x=chg.index, y=chg[col], name=name, line=dict(color=color, width=1), legendgroup=col,
                    hovertemplate="%{y:.2f}%", row=1, col=1)
    fig.add_scatter(x=vol.index, y=vol[col], name=name, line=dict(color=color, width=2), legendgroup=col,
                    showlegend=False, hovertemplate="%{y:.2f}", row=2, col=1)
house_style(fig, 600)
fig.update_layout(margin=dict(t=40, b=40, l=60), legend=dict(y=-0.06, yanchor="top"))
fig.update_yaxes(ticksuffix="%", row=1, col=1)
fig.update_yaxes(ticksuffix="%", rangemode="tozero", row=2, col=1)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Bitcoin swings far more than the dollar from day to day.** [Bitcoin versus the dollar: daily changes]{.fig-sub} On the same trading days, bitcoin's daily price
changes are about ten times as large as the dollar's. Both series use the dollar index's trading days,
October 12, 2021, to October 9, 2026. Source: Coinbase via FRED, CBBTCUSD; Board of Governors via FRED,
DTWEXBGS; accessed 2026-10-18.
:::
