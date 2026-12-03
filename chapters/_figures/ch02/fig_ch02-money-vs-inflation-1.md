```{python}
m2, cpi = yoy("M2SL").loc["2009":], yoy("CPIAUCSL").loc["2009":]
fig = go.Figure()
fig.add_scatter(x=m2.index, y=m2, name="M2 growth", line=dict(color=TEAL, width=2.5),
                hovertemplate="%{y:.1f}%")
fig.add_scatter(x=cpi.index, y=cpi, name="CPI inflation", line=dict(color=COPPER, width=2.5),
                hovertemplate="%{y:.1f}%")

# The 2010s, averaged the way Section 2.8 does: growth between annual-average levels.
ann = lambda s: s.groupby(s.index.year).mean()
M, C = ann(fred("M2SL")), ann(fred("CPIAUCSL"))
m2_10s = ((M[2019] / M[2009]) ** (1 / 10) - 1) * 100
cpi_10s = (C.pct_change() * 100).loc[2010:2019].mean()
a, b = pd.Timestamp("2010-01-01"), pd.Timestamp("2020-01-01")
fig.add_vrect(x0=a, x1=b, fillcolor="#F1F3F3", opacity=1, line_width=0, layer="below")
fig.add_annotation(x=a + pd.DateOffset(months=4), y=m2.max() * 0.8, showarrow=False,
                   xanchor="left", align="left",   # left-anchored so a phone's narrow plot keeps it clear of the axis
                   text=f"<b>2010–19</b><br>M2 +{m2_10s:.1f}% a year<br>prices +{cpi_10s:.1f}% a year")

# The 2020-22 surge: two-year M2 growth, labeled at the growth peak, and the inflation peak.
lvl = fred("M2SL")
s0, s1 = pd.Timestamp("2020-02-01"), pd.Timestamp("2022-02-01")
fig.add_vrect(x0=s0, x1=s1, fillcolor="#E5F1F1", opacity=1, line_width=0, layer="below")
mp = m2.idxmax()
fig.add_annotation(x=mp, y=m2[mp], ax=30, ay=0, xanchor="left",
                   text=f"<b>2020–22</b><br>M2 +{(lvl[s1] / lvl[s0] - 1) * 100:.0f}%<br>in two years",
                   font=dict(color=LABEL_COLOR[TEAL]))
pk = cpi.loc["2021":"2023"].idxmax()
fig.add_scatter(x=[pk], y=[cpi[pk]], mode="markers", hoverinfo="skip",
                marker=dict(color=COPPER, size=8, line=dict(color="white", width=1.5)))
fig.add_annotation(x=pk, y=cpi[pk], ax=40, ay=-30, xanchor="left",
                   text=f"{cpi[pk]:.1f}%, {pk:%B %Y}", font=dict(color=LABEL_COLOR[COPPER]))

house_style(fig, 420)
fig.update_layout(margin=dict(t=10))
fig.update_yaxes(ticksuffix="%", range=[min(m2.min(), cpi.min()) - 2, m2.max() * 1.08])
# Fixed x range: Plotly would otherwise widen the axis to fit the annotation text.
fig.update_xaxes(range=[m2.index[0], max(m2.index[-1], cpi.index[-1]) + pd.DateOffset(months=2)])
label_lines(fig)   # names at the line ends instead of a legend
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Fast money growth came with low inflation in the 2010s and high inflation in 2021–22.**
[M2 money stock and consumer price index, % change on a year earlier]{.fig-sub} The 2010s averages
are growth rates between annual-average levels, as in Section 2.8. The darker band marks February 2020 to
February 2022. Source: FRED (M2SL, CPIAUCSL).
:::
