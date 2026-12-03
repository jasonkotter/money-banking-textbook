```{python}
ff = monthly(fred("FEDFUNDS").loc["1960-01-01":])
core = yoy("PCEPILFE")
real = (ff - core).dropna()
end = real.index[-1]

fig = go.Figure()
# neutral-rate band: 0.5%-1.5%, drawn only from 2012, when the Fed began publishing longer-run projections
fig.add_shape(type="rect", x0="2012-01-01", x1=end, y0=0.5, y1=1.5, fillcolor=LIGHT, opacity=0.45,
              line_width=0, layer="below")
fig.add_annotation(x="2015-01-01", y=0.5, text="neutral-rate range", ax=0, ay=36, arrowcolor="#5F7A68",
                   font=dict(size=11, color="#5F7A68"))
fig.add_scatter(x=ff.index, y=ff, mode="lines", line=dict(color=GRAY, width=1.4),
                name="Federal funds rate", hovertemplate="%{y:.2f}%<extra>Fed funds</extra>")
fig.add_scatter(x=real.index, y=real, mode="lines", line=dict(color=TEAL, width=2.2),
                name="Real rate (minus core PCE inflation)",
                hovertemplate="%{y:.1f}%<extra>Real rate</extra>")
recession_bands(fig, "1960-01-01")
fig.add_hline(y=0, line=dict(color=INK, width=1))

lo75 = real.loc["1974":"1977"].idxmin()
hi81 = real.idxmax()
lo22 = real.loc["2020":].idxmin()
for d, ax, ay in [(lo75, 0, 22), (hi81, 30, -8), (lo22, -10, 22)]:
    fig.add_annotation(x=d, y=real[d], text=f"{real[d]:+.1f}% ({d:%Y})".replace("-", "−"), ax=ax, ay=ay,
                       xanchor="left" if ax > 0 else "center", arrowcolor=GRAY, font=dict(size=11))

house_style(fig, 480)
fig.update_layout(legend=dict(y=-0.32, yanchor="top", entrywidth=270), margin=dict(t=40, b=10))
fig.update_xaxes(range=["1960-01-01", end])
fig.update_yaxes(title="Percent", range=[-8.5, 20.5], dtick=5)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Policy was loosest in 2022 and tightest in 1981.** [The real federal funds rate, since 1960]{.fig-sub} Taking out inflation, policy was loosest in early 2022,
when the real rate fell to about −5½%, the lowest since 1960, and tightest in 1981, when it passed 10%. It rose to
2.6% by mid-2024. The real rate is the monthly federal funds rate minus core PCE inflation over the previous 12
months. The pale gray band marks 0.5% to 1.5%, a rough range for the neutral real rate, drawn from 2012 on. Shaded bands
are recessions. Source: Board of Governors, BEA, and NBER, via FRED (FEDFUNDS, PCEPILFE, USREC).
:::
