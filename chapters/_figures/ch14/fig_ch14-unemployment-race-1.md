```{python}
groups = [("LNS14000031", "Black men", TEAL, "solid"), ("LNS14000032", "Black women", TEAL, "dash"),
          ("LNS14000028", "White men", GRAY, "solid"), ("LNS14000029", "White women", GRAY, "dash")]
rate = {sid: monthly(fred(sid)) for sid, *_ in groups}
ratio = (rate["LNS14000031"] / rate["LNS14000028"]).loc["1972":]
ratio_12 = ratio.rolling(12, min_periods=10).mean()

def annual(sid, year):
    return fred(sid).loc[str(year)].mean()

fig = make_subplots(rows=2, cols=1, row_heights=[0.6, 0.4], vertical_spacing=0.12,
                    subplot_titles=("(a) Unemployment rate, 2000-2026", "(b) Ratio, Black men to white men"))
for sid, name, color, dash in groups:
    s = rate[sid].loc["2000":]
    fig.add_scatter(x=s.index, y=s, mode="lines", name=name, line=dict(color=color, width=2, dash=dash),
                    hovertemplate=f"%{{y:.1f}}%<extra>{name}</extra>", row=1, col=1)
apr = pd.Timestamp("2020-04-01")
recession_bands(fig, "2000-01-01", row=1, col=1)   # after the traces: Plotly skips shapes on an empty panel
for sid, txt, ay in [("LNS14000029", "White women", -18), ("LNS14000028", "White men", 8)]:
    v = rate[sid][apr]
    fig.add_annotation(x=apr, y=v, text=f"{txt}<br>{v:.1f}%", showarrow=True, arrowhead=0, ax=20, ay=ay,
                       xanchor="left", align="left", font=dict(size=11, color="#4F5757"),
                       bgcolor="rgba(255,255,255,0.85)", row=1, col=1)

fig.add_scatter(x=ratio.index, y=ratio, mode="lines", line=dict(color=TEAL, width=1), opacity=0.35,
                name="Ratio, monthly", hovertemplate="%{x|%b %Y}: %{y:.2f}<extra>Monthly ratio</extra>", row=2, col=1)
fig.add_scatter(x=ratio_12.index, y=ratio_12, mode="lines", line=dict(color=TEAL, width=2.4),
                name="Ratio, 12-month average", hovertemplate="%{x|%b %Y}: %{y:.2f}<extra>12-month average</extra>",
                row=2, col=1)
fig.add_hline(y=2, line=dict(color=INK, width=1, dash="dot"), row=2, col=1)
for year, side, dx in [(1972, "left", 30), (2025, "right", -30)]:
    v = annual("LNS14000031", year) / annual("LNS14000028", year)
    fig.add_annotation(x=f"{year}-07-01", y=v, text=f"{year} average: {v:.1f}", showarrow=True, arrowhead=0,
                       ax=dx, ay=40, xanchor=side, font=dict(size=12, color=TEAL), bgcolor="rgba(255,255,255,0.85)",
                       row=2, col=1)

house_style(fig, 720)
fig.update_layout(margin=dict(t=40, b=10),
                  legend=dict(y=-0.07, yanchor="top", entrywidth=185))
fig.update_yaxes(ticksuffix="%", rangemode="tozero", row=1, col=1)
fig.update_yaxes(range=[0.9, 3.2], dtick=0.5, row=2, col=1)
fig.update_xaxes(dtick="M60", tickformat="%Y", row=1, col=1)
fig.update_xaxes(dtick="M120", tickformat="%Y", row=2, col=1)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Black men are unemployed at about twice the rate of white men.** [Unemployment by race and sex]{.fig-sub} Black men have been unemployed at about twice the rate of white men
for fifty years, and in April 2020 white women's unemployment jumped above white men's. Ages 20 and over. Panel (a):
shaded areas are recessions, and the labels are April 2020 rates. Panel (b): Black men's rate divided by white men's,
1972-2026; the labels are ratios of annual-average rates. Source: BLS Current Population Survey via FRED
(LNS14000028, LNS14000029, LNS14000031, LNS14000032); NBER via FRED (USREC).
:::
