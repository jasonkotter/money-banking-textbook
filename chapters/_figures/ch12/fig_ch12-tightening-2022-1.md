```{python}
A, B = "2021-01-01", "2025-12-31"
ff = monthly(fred("FEDFUNDS")).loc[A:B]
core = yoy("PCEPILFE").loc[A:B]
real = (ff - core).dropna()
t10 = fred("DGS10").loc[A:B].dropna()
mort = fred("MORTGAGE30US").loc[A:B].dropna()
spx = fred("SP500").loc[A:B].dropna()
usd = fred("DTWEXBGS").loc[A:B].dropna()
loans = fred("TOTLL")
loan_g = ((loans / loans.shift(52) - 1) * 100).loc[A:B]   # weekly series: 52 weeks back
be = fred("T10YIE").loc[A:B].dropna()
un = monthly(fred("UNRATE")).loc[A:B]

titles = ("1. Policy rate: nominal and real (%)", "2. Market rates (%)", "3. Stocks: S&P 500",
          "4. Broad dollar index", "5. Bank loans, 12-month growth (%)", "6. 10-year breakeven inflation (%)",
          "7. Inflation and unemployment (%)")
fig = make_subplots(rows=7, cols=1, shared_xaxes=True, vertical_spacing=0.035, subplot_titles=titles)

def line(s, row, color, label, fmt="%{y:.2f}%", lx=None, ly=None):
    fig.add_scatter(x=s.index, y=s, mode="lines", line=dict(color=color, width=2), showlegend=False, name=label,
                    hovertemplate=f"{fmt}<extra>{label}</extra>", row=row, col=1)
    if lx:   # label the line directly instead of a legend
        fig.add_annotation(x=lx, y=ly, text=label, showarrow=False, xanchor="left",
                           font=dict(size=11, color=color), row=row, col=1)

line(ff, 1, GRAY, "federal funds", lx="2023-09-01", ly=6.7)
line(real, 1, TEAL, "real federal funds", "%{y:.1f}%", lx="2023-09-01", ly=-2.0)
line(t10, 2, TEAL, "10-year Treasury", lx="2024-01-01", ly=2.6)
line(mort, 2, COPPER, "30-year mortgage", lx="2024-01-01", ly=8.3)
line(spx, 3, TEAL, "S&P 500", "%{y:,.0f}")
line(usd, 4, TEAL, "dollar index", "%{y:.1f}")
line(loan_g, 5, TEAL, "loans and leases", "%{y:.1f}%")
line(be, 6, TEAL, "breakeven", "%{y:.2f}%")
line(core, 7, COPPER, "core PCE inflation", "%{y:.1f}%", lx="2022-09-01", ly=6.4)
line(un, 7, INDIGO, "unemployment", "%{y:.1f}%", lx="2024-01-01", ly=5.2)

marks = [("2022-03-16", "first increase"), ("2023-03-10", "SVB fails"), ("2023-07-26", "last increase")]
for r in range(1, 8):
    for d, _ in marks:
        fig.add_vline(x=d, line=dict(color=GRAY, dash="dot", width=1), row=r, col=1)
for r, y in ((1, 0), (5, 0)):
    fig.add_hline(y=y, line=dict(color=INK, width=1), row=r, col=1)

hi = usd.loc["2022"].idxmax()
fig.add_annotation(x=hi, y=usd[hi], text=f"{usd[hi]:.1f}, {hi:%b. %d, %Y}", ax=40, ay=10, xanchor="left",
                   arrowcolor=GRAY, font=dict(size=11), row=4, col=1)
pk = be.idxmax()
fig.add_annotation(x=pk, y=be[pk], text=f"{be[pk]:.2f}%, {pk:%b. %Y}", ax=40, ay=4, xanchor="left",
                   arrowcolor=GRAY, font=dict(size=11), row=6, col=1)

house_style(fig, 1500)
fig.update_layout(hovermode="x unified", margin=dict(t=50))
fig.update_xaxes(range=[A, B])
fig.update_yaxes(range=[-6, 8], dtick=2, row=1, col=1)
fig.update_yaxes(range=[0, 9], dtick=2, row=2, col=1)
fig.update_yaxes(range=[1.8, 3.2], dtick=0.4, row=6, col=1)
fig.update_yaxes(range=[0, 7], dtick=2, row=7, col=1)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. In 2022–23, markets moved within months and inflation took two years.** [The 2022–2023 tightening, channel by channel]{.fig-sub} Rates, the dollar, and lending moved within months,
inflation fell over two years, and unemployment rose less than a point by mid-2024. The real federal funds rate is the
monthly federal funds rate minus core PCE inflation over the previous 12 months; loan growth is the change in bank
loans and leases from 52 weeks earlier. Dotted lines mark the first increase (March 2022), the failure of Silicon
Valley Bank (March 2023), and the last increase (July 2023). Source: Board of Governors H.15, H.8, and H.10, Freddie
Mac, S&P Dow Jones Indices, BEA, BLS, and the Federal Reserve Bank of St. Louis, via FRED (FEDFUNDS, PCEPILFE, DGS10, MORTGAGE30US, SP500, DTWEXBGS, TOTLL,
T10YIE, UNRATE).
:::
