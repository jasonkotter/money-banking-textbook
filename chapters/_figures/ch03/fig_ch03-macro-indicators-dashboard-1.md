```{python}
start = "2022-01-01"
cpi, pce = yoy("CPIAUCSL").loc[start:], yoy("PCEPI").loc[start:]
u3 = monthly(fred("UNRATE")).loc[start:]
jobs = fred("PAYEMS").diff().loc[start:]
fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.07,
                    subplot_titles=("(a) Inflation, percent change from a year earlier",
                                    "(b) Unemployment rate (U3)", "(c) Monthly change in payrolls (thousands)"))
fig.add_scatter(x=cpi.index, y=cpi, name="CPI inflation", line=dict(color=TEAL, width=2), hovertemplate="%{y:.1f}%", row=1, col=1)
fig.add_scatter(x=pce.index, y=pce, name="PCE inflation", line=dict(color=COPPER, width=2), hovertemplate="%{y:.1f}%", row=1, col=1)
fig.add_hline(y=2, line=dict(color=GRAY, dash="dash", width=1), annotation_text="2% target",
              annotation_position="top left", row=1, col=1)
fig.add_scatter(x=u3.index, y=u3, name="Unemployment rate", line=dict(color=INK, width=2), hovertemplate="%{y:.1f}%",
                showlegend=False, row=2, col=1)
fig.add_hline(y=4, line=dict(color=GRAY, dash="dash", width=1), annotation_text="about 4%",
              annotation_position="top left", row=2, col=1)
fig.add_bar(x=jobs.index, y=jobs, name="Payroll change", marker_color=INDIGO, showlegend=False,
            hovertemplate="%{y:+,.0f}k", row=3, col=1)
for d, txt, y in [("2026-03-18", "March 2026 meeting: hold", 0.97), ("2026-09-17", "Sept 2026: rate raised", 0.80)]:
    fig.add_vline(x=pd.Timestamp(d).timestamp() * 1000, line=dict(color=BLUE, width=1.5, dash="dot"))
    fig.add_annotation(x=d, y=y, xref="x", yref="y domain", text=txt, showarrow=False, yanchor="top",
                       xanchor="right", xshift=-3, bgcolor="rgba(255,255,255,0.85)", font=dict(size=12, color=BLUE))
house_style(fig, 720)
fig.update_layout(margin=dict(t=40, b=40), legend=dict(y=-0.04, yanchor="top"))
fig.update_yaxes(ticksuffix="%", row=1, col=1)
fig.update_yaxes(ticksuffix="%", row=2, col=1)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. In March 2026, the data pointed the Fed toward holding rates.** [A macro dashboard: inflation, unemployment, and jobs]{.fig-sub} As of March 2026, inflation was steady
above target, unemployment was drifting above 4 percent, and job growth was weak: the data behind the Fed's
decision to hold. October 2025 is missing for CPI and unemployment. Source: FRED (CPIAUCSL, PCEPI, UNRATE, PAYEMS).
:::
