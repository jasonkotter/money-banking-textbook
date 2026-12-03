```{python}
cpi, pce = yoy("CPIAUCSL").loc["2000":], yoy("PCEPI").loc["2000":]
fig = go.Figure()
fig.add_scatter(x=cpi.index, y=cpi, name="CPI", line=dict(color=TEAL, width=2.5), hovertemplate="%{y:.1f}%")
fig.add_scatter(x=pce.index, y=pce, name="PCE", line=dict(color=COPPER, width=2.5), hovertemplate="%{y:.1f}%")
recession_bands(fig, "2000-01-01")
house_style(fig, 420)
fig.update_layout(margin=dict(t=10))
fig.update_yaxes(ticksuffix="%")
label_lines(fig)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. PCE inflation tells the same story as CPI, a little lower.** [Consumer price index and PCE price
index, % change on a year earlier]{.fig-sub} PCE inflation usually runs a few tenths of a point below CPI
inflation. Shaded bands are recessions. Source: FRED (CPIAUCSL, PCEPI, USREC).
:::
