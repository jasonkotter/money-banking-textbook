```{python}
u3, u4 = monthly(fred("UNRATE")).loc["1994":], monthly(fred("U4RATE")).loc["1994":]
gap = u4 - u3
fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.08, row_heights=[0.72, 0.28],
                    subplot_titles=("(a) Unemployment rate, U3 and U4", "(b) Gap: U4 minus U3 (percentage points)"))
fig.add_scatter(x=u4.index, y=u4, name="U4 (adds discouraged workers)", line=dict(color=COPPER, width=2),
                hovertemplate="%{y:.1f}%", row=1, col=1)
fig.add_scatter(x=u3.index, y=u3, name="U3 (official rate)", line=dict(color=TEAL, width=2),
                hovertemplate="%{y:.1f}%", row=1, col=1)
fig.add_scatter(x=gap.index, y=gap, name="U4 − U3", line=dict(color=INK, width=1.5), showlegend=False,
                hovertemplate="%{y:.2f} pp", row=2, col=1)
t = pd.Timestamp("2010-10-01")
fig.add_annotation(x=t, y=gap[t], text=f"Oct 2010: {gap[t]:.1f} pp", ax=40, ay=-25, arrowcolor=GRAY,
                   font=dict(size=12, color=INK), row=2, col=1)
recession_bands(fig, "1994-01-01", row="all", col=1)
house_style(fig, 600)
fig.update_layout(margin=dict(t=40, b=40), legend=dict(y=-0.06, yanchor="top"))
fig.update_yaxes(ticksuffix="%", row=1, col=1)
fig.update_yaxes(rangemode="tozero", row=2, col=1)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. The gap between U3 and U4 widened after 2008 but not after COVID.** [U3 and U4 unemployment rates]{.fig-sub} U4 always runs above U3, but the gap widened for years after
the 2008 crisis and barely moved after the short COVID recession. October 2025 is missing in both series and
shows as a break. Shaded bands are recessions. Source: FRED (UNRATE, U4RATE, USREC).
:::
