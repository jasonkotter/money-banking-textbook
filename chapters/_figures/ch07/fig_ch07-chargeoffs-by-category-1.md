```{python}
cats = [("CORSFRMACBS", "Single-family mortgages", TEAL, 2.5),
        ("CORCCACBS", "Credit cards", COPPER, 2.5),
        ("CORCREXFACBS", "Commercial real estate", GRAY, 1.5),
        ("CORBLACBS", "Business loans", "#B5AE9F", 1.5),
        ("CORCACBS", "Consumer loans", "#687070", 1.5)]
fig = go.Figure()
for sid, name, color, width in cats:
    s = fred(sid).loc["1991":]
    avg = s.loc["2025"].mean()
    fig.add_scatter(x=s.index, y=s, name=f"{name} (2025: {avg:.2f}%)", line=dict(color=color, width=width),
                    hovertemplate="%{y:.2f}%")
recession_bands(fig, "1991-01-01")
house_style(fig, 500)
fig.update_layout(margin=dict(t=20, b=40), legend=dict(y=-0.25, yanchor="top"))
fig.update_yaxes(ticksuffix="%", title="Net charge-offs, % of loans (annualized)", rangemode="tozero")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Collateral keeps losses low, until the collateral itself loses value.** [Charge-off rates by loan type]{.fig-sub} Charge-off rates track collateral: secured loans usually lose
little, but mortgages lost as much as business loans in 2009-2010 when house prices fell. All U.S. commercial
banks, seasonally adjusted; legend values are 2025 averages of four quarters. Click a legend entry to hide a
line. Shaded bands are recessions. Source: Board of Governors via FRED (CORSFRMACBS, CORCREXFACBS, CORBLACBS,
CORCACBS, CORCCACBS, USREC), accessed 2026-10-19.
:::
