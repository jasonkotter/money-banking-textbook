```{python}
start = "2000-01-01"
m2, base = fred("M2SL").loc[start:], fred("BOGMBASE").loc[start:]
res, cur = fred("TOTRESNS").loc[start:], fred("CURRSL").loc[start:]
deposits = m2 - cur                       # noncurrency M2: bank deposits plus retail money funds
multiplier = m2 / base
cd, rd = cur / deposits * 100, res / deposits * 100

fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1,
                    subplot_titles=("(a) Money multiplier: M2 ÷ monetary base",
                                    "(b) Public currency and reported reserves per dollar of noncurrency M2"))
fig.add_scatter(x=multiplier.index, y=multiplier, name="M2 ÷ base", line=dict(color=INK, width=2),
                hovertemplate="%{y:.1f}", row=1, col=1)
fig.add_scatter(x=cd.index, y=cd, name="Currency ÷ noncurrency M2", line=dict(color=COPPER, width=2),
                hovertemplate="%{y:.1f}%", row=2, col=1)
fig.add_scatter(x=rd.index, y=rd, name="Reported reserves ÷ noncurrency M2", line=dict(color=TEAL, width=2),
                hovertemplate="%{y:.1f}%", row=2, col=1)
recession_bands(fig, start, row="all", col=1)
house_style(fig, 640)
fig.update_layout(legend=dict(y=-0.16, yanchor="top"), margin=dict(t=50, b=90))
fig.update_yaxes(rangemode="tozero", row=1, col=1)
fig.update_yaxes(ticksuffix="%", rangemode="tozero", row=2, col=1)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. The money multiplier collapsed after 2008.** [The money multiplier, since 2000]{.fig-sub} The ratio of M2 to the monetary base fell from about 9 before 2008 to
under 3 in 2014 as the base expanded much faster than M2. Panel (b) shows that reported reserves rose sharply
relative to noncurrency M2 while the public's currency ratio changed little. Both ratios are proxies: noncurrency
M2 includes retail money market funds; TOTRESNS excludes vault cash after March 2020; M2 and currency are seasonally
adjusted while the base and reserves are not. The components therefore do not reproduce panel (a) exactly, and the
figure does not identify why banks lent as they did. Shaded bands are recessions.
Source: FRED (M2SL, BOGMBASE, TOTRESNS, CURRSL, USREC).
:::
