```{python}
start, end = "2025-01-01", "2026-09-30"
head = yoy("CPIAUCSL").loc[start:end]          # matched by date: October 2025 stays blank
core = yoy("CPILFESL").loc[start:end]
unrate = monthly(fred("UNRATE")).loc[start:end]
lo, hi = fred("DFEDTARL").loc[start:], fred("DFEDTARU").loc[start:]

fig = make_subplots(rows=3, cols=1, shared_xaxes=True, row_heights=[0.44, 0.28, 0.28], vertical_spacing=0.07,
                    subplot_titles=("(a) CPI inflation, %", "(b) Unemployment rate, %", "(c) Fed funds target range, %"))
fig.add_hline(y=2, line=dict(color=INK, width=1.2, dash="dot"), row=1, col=1)
fig.add_scatter(x=head.index, y=head, mode="lines+markers", line=dict(color=TEAL, width=2.4), marker=dict(size=5),
                name="Headline CPI", hovertemplate="%{y:.2f}%<extra>Headline</extra>", row=1, col=1)
fig.add_scatter(x=core.index, y=core, mode="lines+markers", line=dict(color=COPPER, width=2), marker=dict(size=5),
                name="Core CPI (excludes food and energy)", hovertemplate="%{y:.2f}%<extra>Core</extra>",
                row=1, col=1)
for d, ay in [("2026-02-01", 24), ("2026-03-01", -24), ("2026-05-01", -20), ("2026-08-01", -22),
              ("2026-09-01", -20)]:
    fig.add_annotation(x=d, y=head[d], text=f"{head[d]:.1f}%", showarrow=True, arrowhead=0, ax=0, ay=ay,
                       font=dict(size=11, color=TEAL), row=1, col=1)
fig.add_annotation(x="2025-10-01", y=0.04, yref="y domain", text="no October<br>2025 data", showarrow=False,
                   yanchor="bottom", font=dict(size=10, color="#687070"), row=1, col=1)

fig.add_scatter(x=unrate.index, y=unrate, mode="lines+markers", line=dict(color=INDIGO, width=2.2), marker=dict(size=5),
                showlegend=False, hovertemplate="%{y:.1f}%<extra>Unemployment</extra>", row=2, col=1)

fig.add_scatter(x=lo.index, y=lo, mode="lines", line=dict(width=0, shape="hv"), hoverinfo="skip", showlegend=False,
                row=3, col=1)
fig.add_scatter(x=hi.index, y=hi, mode="lines", line=dict(color=TEAL, width=1, shape="hv"), fill="tonexty",
                fillcolor="rgba(0,124,132,0.22)", showlegend=False, customdata=lo.reindex(hi.index),
                hovertemplate="%{customdata:.2f}%-%{y:.2f}%<extra>Target range</extra>", row=3, col=1)

for d, txt, y in [("2026-04-29", "Apr. 29: hold", 0.05), ("2026-09-16", "Sept. 16: raise", 0.62)]:
    fig.add_vline(x=pd.Timestamp(d).timestamp() * 1000, line=dict(color=INK, width=1, dash="dot"), row="all", col=1)
    fig.add_annotation(x=d, y=y, text=txt, showarrow=False, xanchor="right", yanchor="bottom", xshift=-4,
                       yref="y domain", font=dict(size=11), bgcolor="rgba(255,255,255,0.85)", row=3, col=1)

house_style(fig, 720)
fig.update_layout(margin=dict(t=40, b=10), legend=dict(y=-0.1, yanchor="top", entrywidth=260))
fig.update_yaxes(ticksuffix="%", range=[1.8, 4.8], row=1, col=1)
fig.update_yaxes(ticksuffix="%", range=[3.8, 4.7], row=2, col=1)
fig.update_yaxes(ticksuffix="%", range=[3.2, 4.6], row=3, col=1)
fig.update_xaxes(range=["2024-12-15", "2026-10-20"], dtick="M6", tickformat="%b<br>%Y")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. In 2026, an energy shock met a weak labor market.** [What the committee saw in 2026]{.fig-sub} Energy pushed inflation up in spring 2026 while the labor market
stayed weak; the committee held in April and raised its target range in September. Twelve-month changes are matched
by date, so the missing October 2025 observation leaves a gap rather than shifting the comparison. Inflation is the
12-month change; dotted line in panel (a): the 2% target. Source: BLS via FRED (CPIAUCSL, CPILFESL, UNRATE); Board of Governors via FRED
(DFEDTARL, DFEDTARU).
:::
