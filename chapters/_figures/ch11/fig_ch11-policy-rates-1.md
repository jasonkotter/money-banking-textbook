```{python}
start, end = "2015-12-17", "2026-10-19"
lo, hi = fred("DFEDTARL").loc[start:end], fred("DFEDTARU").loc[start:end]
effr = fred("EFFR").loc[start:end].dropna()
ior = pd.concat([fred("IOER"), fred("IORB")]).sort_index().loc[start:end]   # IOER until July 28, 2021, then IORB
disc = fred("DPCREDIT").loc[start:"2020-03-15"]
gap = (effr - ior.reindex(effr.index)).dropna()
res = fred("WRESBAL").loc[start:end] / 1e6                                  # millions -> trillions

fig = make_subplots(rows=3, cols=1, shared_xaxes=True, row_heights=[0.5, 0.25, 0.25], vertical_spacing=0.06,
                    subplot_titles=("(a) Target range, federal funds rate, and interest on reserves, %",
                                    "(b) Federal funds rate minus interest on reserves, percentage points",
                                    "(c) Reserve balances, trillions of dollars"))
fig.add_scatter(x=lo.index, y=lo, mode="lines", line=dict(width=0, shape="hv"), hoverinfo="skip",
                showlegend=False, row=1, col=1)
fig.add_scatter(x=hi.index, y=hi, mode="lines", line=dict(width=0, shape="hv"), fill="tonexty",
                fillcolor="rgba(0,124,132,0.16)", name="Target range", hovertemplate="top %{y:.2f}%<extra></extra>",
                row=1, col=1)
fig.add_scatter(x=disc.index, y=disc, mode="lines", line=dict(color=GRAY, width=1.4, dash="dash", shape="hv"),
                name="Discount rate (to March 2020)", hovertemplate="%{y:.2f}%<extra>Discount rate</extra>",
                row=1, col=1)
fig.add_scatter(x=ior.index, y=ior, mode="lines", line=dict(color=COPPER, width=1.2, shape="hv"),
                name="Interest on reserves (IOER, then IORB)", hovertemplate="%{y:.2f}%<extra>IOR</extra>",
                row=1, col=1)
fig.add_scatter(x=effr.index, y=effr, mode="lines", line=dict(color=TEAL, width=2.2),
                name="Effective federal funds rate", hovertemplate="%{y:.2f}%<extra>EFFR</extra>", row=1, col=1)
fig.add_scatter(x=gap.index, y=gap, mode="lines", line=dict(color=TEAL, width=1.2), showlegend=False,
                hovertemplate="%{y:.2f} points<extra>EFFR − IOR</extra>", row=2, col=1)
fig.add_hline(y=0, line=dict(color=INK, width=1), row=2, col=1)
fig.add_scatter(x=res.index, y=res, mode="lines", line=dict(color=INDIGO, width=2), showlegend=False,
                hovertemplate="$%{y:.2f}T<extra>Reserves</extra>", row=3, col=1)

d = pd.Timestamp("2019-09-17")
fig.add_annotation(x=d, y=effr[d], text=f"Sept. 17, 2019: EFFR {effr[d]:.2f}%,<br>SOFR {fred('SOFR')[d]:.2f}%, "
                   f"top of range {hi[d]:.2f}%", showarrow=True, arrowhead=0, ax=25, ay=-75, xanchor="left",
                   font=dict(size=11), bgcolor="rgba(255,255,255,0.85)", row=1, col=1)
fig.add_annotation(x=pd.Timestamp("2020-03-16"), y=1.6, text="Mar. 16, 2020: discount rate<br>moved to the top",
                   showarrow=True, arrowhead=0, ax=110, ay=24, xanchor="left", font=dict(size=11), row=1, col=1)
r = res.loc["2019"].idxmin()
fig.add_annotation(x=r, y=res[r], text=f"${res[r]:.2f}T", showarrow=True, arrowhead=0, ax=0, ay=22,
                   font=dict(size=11), row=3, col=1)
house_style(fig, 760)
fig.update_layout(margin=dict(t=40, b=10), legend=dict(y=-0.06, yanchor="top", entrywidth=0.5, entrywidthmode="fraction"))
fig.update_yaxes(ticksuffix="%", rangemode="tozero", row=1, col=1)
fig.update_yaxes(range=[gap.min() - 0.03, gap.max() + 0.03], row=2, col=1)
fig.update_yaxes(tickprefix="$", ticksuffix="T", rangemode="tozero", row=3, col=1)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. The funds rate has almost always stayed inside its range.** [The federal funds rate, interest on reserves, and reserves, since 2015]{.fig-sub} From December 2015
to October 2026 the federal funds rate stayed inside the target range on all but three days (December 31, 2015,
December 14, 2016, and September 17, 2019). It rose above interest on reserves on 162 days in 2019, when reserves ran
short, and on 7 days in 2020, and it has stayed below that rate every day since July 2021. The discount rate (dashed)
sat half a point above the top of the range until March 2020 and has equaled the top since. The ON RRP rate equals the bottom of the range except from June 2021 to
December 2024, when it sat 0.05 points above it. Source: Board of Governors via FRED (DFEDTARL, DFEDTARU, DPCREDIT,
IOER, IORB, WRESBAL); Federal Reserve Bank of New York via FRED (EFFR, SOFR).
:::
