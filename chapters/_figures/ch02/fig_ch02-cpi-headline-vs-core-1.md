```{python}
head, core = yoy("CPIAUCSL").loc["2018":], yoy("CPILFESL").loc["2018":]
fig = go.Figure()
fig.add_scatter(x=head.index, y=head, name="Headline", line=dict(color=TEAL, width=2.5), hovertemplate="%{y:.1f}%")
fig.add_scatter(x=core.index, y=core, name="Core", line=dict(color=COPPER, width=2.5), hovertemplate="%{y:.1f}%")
recession_bands(fig, "2018-01-01")
for d, ax in [("2022-07-01", -60), ("2023-07-01", 60)]:
    t = pd.Timestamp(d)
    fig.add_annotation(x=t, y=max(head[t], core[t]), yanchor="bottom", ay=-30, ax=ax,
                       text=f"{t:%b %Y}: headline {head[t]:.1f}, core {core[t]:.1f}")
house_style(fig, 420)
fig.update_layout(margin=dict(t=30))
fig.update_yaxes(ticksuffix="%")
label_lines(fig)   # names at the line ends instead of a legend
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. In 2022–23, headline inflation rose higher and fell faster than core.** [Consumer price index, headline and
core (less food and energy), % change on a year earlier]{.fig-sub} Headline inflation peaked in 2022 on food and
energy, then fell below core inflation in 2023, a reversal that signaled persistent inflation underneath.
Shaded bands are recessions. Source: FRED (CPIAUCSL, CPILFESL, USREC).
:::
