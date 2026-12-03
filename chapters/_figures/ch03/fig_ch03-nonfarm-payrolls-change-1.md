```{python}
chg = fred("PAYEMS").diff().loc["2000":]      # thousands of jobs, month over month
CLIP = 1200                                   # keep ordinary months readable
shown = chg.clip(-CLIP, CLIP)
fig = go.Figure(go.Bar(x=chg.index, y=shown, customdata=chg,
                       marker_color=[TEAL if v >= 0 else COPPER for v in chg],
                       hovertemplate="%{x|%b %Y}: %{customdata:+,.0f} thousand<extra></extra>"))
big = chg[chg.abs() > CLIP]                   # one label for the clipped losses, one for the clipped gains
for part, side in [(big[big < 0], -1), (big[big > 0], 1)]:
    if len(part):
        text = "2020: " + ", ".join(f"{d:%b} {v / 1000:+.1f}M" for d, v in part.items())
        fig.add_annotation(x=part.index[len(part) // 2], y=side * CLIP, text=text, showarrow=False,
                           yanchor="bottom" if side > 0 else "top", xanchor="right", xshift=-8,
                           bgcolor="rgba(255,255,255,0.85)", font=dict(size=11, color=INK))
recession_bands(fig, "2000-01-01")
house_style(fig, 460)
fig.update_layout(hovermode="closest", showlegend=False, bargap=0.05, margin=dict(t=20))
fig.update_yaxes(title="Change in jobs (thousands)", range=[-CLIP * 1.25, CLIP * 1.25], tickformat=",")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Recessions show up as long runs of job losses.** [Monthly change in nonfarm payrolls]{.fig-sub} Payrolls usually grow by tens of thousands to a few
hundred thousand a month; recessions show up as long runs of losses. Bars for March through August 2020 are cut off at
±1.2 million and labeled with their actual size. Shaded bands are recessions. Source: FRED (PAYEMS, USREC).
:::
