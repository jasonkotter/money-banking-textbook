```{python}
cs, ts = fred("BAA10Y").dropna(), fred("T10Y2Y").dropna()
peaks = ["1990-07-01", "2001-03-01", "2007-12-01", "2020-02-01"]
fig = make_subplots(rows=2, cols=2, shared_yaxes=True, vertical_spacing=0.16, horizontal_spacing=0.05,
                    subplot_titles=[f"Peak {pd.Timestamp(p):%B %Y}" for p in peaks])
for i, p in enumerate(peaks):
    row, col = i // 2 + 1, i % 2 + 1
    t = pd.Timestamp(p)
    a, b = t - pd.DateOffset(months=36), t + pd.DateOffset(months=18)
    for s, name, color in [(cs, "Credit spread (Baa − 10y)", TEAL), (ts, "Term spread (10y − 2y)", GRAY)]:
        w = s.loc[a:b]
        months = (w.index - t).days / 30.44
        fig.add_scatter(x=months, y=w, name=name, legendgroup=name, showlegend=(i == 0),
                        line=dict(color=color, width=1.6), hovertemplate="%{y:.2f}<extra>" + name + "</extra>",
                        row=row, col=col)
    fig.add_vline(x=0, line=dict(color=INK, width=1, dash="dot"), row=row, col=col)
    fig.add_hline(y=0, line=dict(color=INK, width=0.8), row=row, col=col)
house_style(fig, 600)
fig.update_layout(hovermode="closest", margin=dict(t=40, b=60), legend=dict(y=-0.1, yanchor="top"))
fig.update_xaxes(title="Months from peak", range=[-36, 18], dtick=12, row=2)
fig.update_xaxes(range=[-36, 18], dtick=12, row=1)
fig.update_yaxes(title="Percentage points", col=1)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. The term spread warns early; the credit spread confirms late.** [Both signals around four recessions]{.fig-sub} The term spread turns negative a year or more before most
recessions, while the credit spread reaches its highest level only after each one begins. Each panel runs from 36
months before to 18 months after the NBER business-cycle peak (dotted line). Source: FRED (BAA10Y, T10Y2Y).
:::
