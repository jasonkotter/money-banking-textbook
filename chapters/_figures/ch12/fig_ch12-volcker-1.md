```{python}
A, B = "1977-01-01", "1986-12-01"
ff = monthly(fred("FEDFUNDS")).loc[A:B]
real = (ff - yoy("PCEPILFE")).loc[A:B]
cpi = yoy("CPIAUCSL").loc[A:B]
un = monthly(fred("UNRATE")).loc[A:B]

fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.09, row_heights=[0.62, 0.38],
                    subplot_titles=("Interest rates and inflation (%)", "Unemployment rate (%)"))
for s, color, name, w in [(ff, GRAY, "Federal funds rate", 1.8), (real, TEAL, "Real federal funds rate", 2.4),
                          (cpi, COPPER, "CPI inflation, 12-month", 2.2)]:
    fig.add_scatter(x=s.index, y=s, mode="lines", line=dict(color=color, width=w), name=name,
                    hovertemplate="%{y:.1f}%", row=1, col=1)
fig.add_scatter(x=un.index, y=un, mode="lines", line=dict(color=INDIGO, width=2.4), name="Unemployment rate",
                hovertemplate="%{y:.1f}%", row=2, col=1)
for r in (1, 2):
    recession_bands(fig, A, row=r, col=1)
    for d in ("1979-08-06", "1979-10-06"):
        fig.add_vline(x=d, line=dict(color=GRAY, dash="dot", width=1), row=r, col=1)
fig.layout.shapes = [s for s in fig.layout.shapes if pd.Timestamp(s.x0) <= pd.Timestamp(B)]   # drop later recessions
fig.add_hline(y=0, line=dict(color=INK, width=1), row=1, col=1)

fig.add_annotation(x="1979-10-06", y=23.5, text="Volcker era begins (Aug.-Oct. 1979)",
                   showarrow=False, xanchor="left", xshift=4, font=dict(size=11), row=1, col=1)
pk = ff.idxmax()
fig.add_annotation(x=pk, y=ff[pk], text=f"{ff[pk]:.1f}%, {pk:%b. %Y}", ax=50, ay=-6, xanchor="left",
                   arrowcolor=GRAY, font=dict(size=11), row=1, col=1)
pk = real.idxmax()
fig.add_annotation(x=pk, y=real[pk], text=f"real rate {real[pk]:.1f}%, {pk:%b. %Y}", axref="x", ayref="y", ax="1983-09-01", ay=-1.6,
                   arrowcolor=GRAY, font=dict(size=11, color=TEAL), row=1, col=1)
pk = cpi.idxmax()
fig.add_annotation(x=pk, y=cpi[pk], text=f"{cpi[pk]:.1f}%, {pk:%b. %Y}", ax=-20, ay=-40, xanchor="right",
                   arrowcolor=GRAY, font=dict(size=11, color="#9A5B33"), row=1, col=1)
pk = un.idxmax()
fig.add_annotation(x=pk, y=un[pk], text=f"{un[pk]:.1f}%, {pk:%b. %Y}", ax=50, ay=-4, xanchor="left",
                   arrowcolor=GRAY, font=dict(size=11), row=2, col=1)

house_style(fig, 640)
fig.update_layout(legend=dict(y=-0.08, yanchor="top", entrywidth=200), margin=dict(t=40))
fig.update_xaxes(range=[A, B])
fig.update_yaxes(range=[-3, 25], dtick=5, row=1, col=1)
fig.update_yaxes(range=[4, 12], dtick=2, row=2, col=1)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Volcker broke inflation at the cost of two recessions.** [Breaking inflation, 1977–1986]{.fig-sub} Raising the real rate above 10% brought inflation from nearly 15% to
under 4%, at the cost of two recessions and unemployment of 10.8%. The real rate is the federal funds rate minus core
PCE inflation over the previous 12 months. Dotted lines mark Volcker's first month as chair and the October 1979
change in operating procedure; shaded bands are recessions. Source: Board of Governors, BLS, BEA, and NBER, via FRED
(FEDFUNDS, CPIAUCSL, PCEPILFE, UNRATE, USREC).
:::
