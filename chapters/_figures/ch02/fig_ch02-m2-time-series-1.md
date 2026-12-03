```{python}
m2 = fred("M2SL").loc["2015":] / 1000   # billions -> trillions
a, b = pd.Timestamp("2020-02-01"), pd.Timestamp("2022-02-01")
growth = (m2[b] / m2[a] - 1) * 100
fig = go.Figure(go.Scatter(x=m2.index, y=m2, mode="lines", line=dict(color=TEAL, width=2.5),
                           name="M2", hovertemplate="&#36;%{y:.1f} trillion<extra></extra>"))
fig.add_vrect(x0=a, x1=b, fillcolor="#E5F1F1", opacity=1, line_width=0, layer="below")
fig.add_annotation(x=a + (b - a) / 2, y=m2.max() * 1.04, showarrow=False, yanchor="bottom",
                   text=f"<b>+{growth:.0f}%</b> in two years", font=dict(size=13, color="#0E6268"))
last = m2.index[-1]   # the latest value, marked and labeled at the end of the line
fig.add_scatter(x=[last], y=[m2[last]], mode="markers", hoverinfo="skip",
                marker=dict(color=TEAL, size=8, line=dict(color="white", width=1.5)))
fig.add_annotation(x=last, y=m2[last], text=f"&#36;{m2[last]:.1f} trillion<br>{last:%B %Y}",
                   showarrow=False, xanchor="right", yanchor="top", xshift=-2, yshift=-16, align="right")
house_style(fig, 400)
fig.update_layout(showlegend=False, margin=dict(t=10))
fig.update_yaxes(tickprefix="$", range=[0, m2.max() * 1.12])
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. M2 grew 40 percent in two years.** [M2 money stock, trillions of dollars, seasonally
adjusted]{.fig-sub} The shaded span runs from February 2020 to February 2022. The quantity theory says a surge
like this should eventually raise prices. Source: FRED (M2SL).
:::
