```{python}
v = fred("M2V").loc["1990":]
fig = go.Figure(go.Scatter(x=v.index, y=v, mode="lines", line=dict(color=TEAL, width=2.5),
                           name="M2 velocity", hovertemplate="%{y:.2f}<extra></extra>"))
recession_bands(fig, "1990-01-01")
for d, txt, ay in [("2009-01-01", "Falls after 2008", -40), ("2020-04-01", "Collapses in 2020", 40)]:
    fig.add_annotation(x=d, y=v.asof(pd.Timestamp(d)), text=txt, ax=50, ay=ay)
house_style(fig, 400)
fig.update_layout(showlegend=False, margin=dict(t=10))
fig.update_yaxes(rangemode="tozero")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. The velocity of money is anything but stable.** [M2 velocity: nominal GDP divided by M2,
quarterly]{.fig-sub} M2 velocity has drifted down since the late 1990s and fell sharply after 2008 and in 2020,
so the simple model's assumption of stable velocity rarely holds. Shaded bands are recessions.
Source: FRED (M2V, USREC).
:::
