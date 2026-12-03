```{python}
A, B = "2006-01-01", "2011-12-31"
loans = fred("TOTLL").loc[A:"2010-03-24"] / 1e3       # billions -> trillions; series breaks 2010-03-31
spread = fred("BAA10Y").loc[A:B].dropna()
unrate = fred("UNRATE").loc[A:B]
assets = fred("WALCL").loc[A:B] / 1e6                 # millions -> trillions

fig = make_subplots(rows=4, cols=1, shared_xaxes=True, vertical_spacing=0.06,
                    subplot_titles=("Bank loans and leases ($ trillions)", "Baa-Treasury spread (points)",
                                    "Unemployment rate (%)", "Fed total assets ($ trillions)"))
panels = [(loans, TEAL, "$%{y:.2f}T"), (spread, COPPER, "%{y:.2f} points"),
          (unrate, INDIGO, "%{y:.1f}%"), (assets, BLUE, "$%{y:.2f}T")]
for i, (s, color, fmt) in enumerate(panels, start=1):
    fig.add_scatter(x=s.index, y=s, mode="lines", line=dict(color=color, width=2.2), showlegend=False,
                    hovertemplate=f"%{{x|%b %d, %Y}}: {fmt}<extra></extra>", row=i, col=1)
    recession_bands(fig, A, row=i, col=1)
    fig.add_vline(x="2008-09-15", line=dict(color=GRAY, dash="dot", width=1), row=i, col=1)

# loans: the WaMu/credit-line step and the break in the series
fig.add_annotation(x="2008-10-15", y=loans["2008-10-15"], text="WaMu takeover,<br>credit-line drawdowns",
                   ax=-95, ay=-6, arrowcolor=GRAY, font=dict(size=11), align="right", xanchor="right", row=1, col=1)
fig.add_annotation(x=loans.index[-1], y=loans.iloc[-1], text="series breaks<br>Mar. 2010", ax=40, ay=-22,
                   arrowcolor=GRAY, font=dict(size=11, color=GRAY), row=1, col=1)
pk = spread.idxmax()
fig.add_annotation(x=pk, y=spread[pk], text=f"{spread[pk]:.2f}, {pk:%b. %Y}", ax=50, ay=-12,
                   arrowcolor=GRAY, font=dict(size=11), xanchor="left", row=2, col=1)
pk = unrate.idxmax()
fig.add_annotation(x=pk, y=unrate[pk], text=f"{unrate[pk]:.1f}%, {pk:%b. %Y}", ax=20, ay=-22,
                   arrowcolor=GRAY, font=dict(size=11), xanchor="left", row=3, col=1)
a0, a1 = assets.loc[:"2008-09-10"].iloc[-1], assets.loc[:"2008-12-17"].iloc[-1]
fig.add_annotation(x="2008-12-17", y=a1, text=f"{a0:.2f} to {a1:.2f} in three months", ax=40, ay=-18,
                   arrowcolor=GRAY, font=dict(size=11), xanchor="left", row=4, col=1)

house_style(fig, 820)
fig.update_layout(hovermode="x unified", margin=dict(t=60))
fig.update_xaxes(range=[A, B])
fig.update_yaxes(rangemode="tozero", row=2, col=1)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. In 2008, a financial panic became a deep recession.** [From panic to recession]{.fig-sub} Bank lending stalled in mid-2008 and fell through early 2010, the spread and
unemployment soared, and the Fed's balance sheet more than doubled in three months. Loans and leases at all commercial
banks are weekly and end on March 24, 2010, when an accounting change moved securitized loans onto bank balance sheets
and broke the series. Shading marks the recession of December 2007 to June 2009; the dotted line marks Lehman's
bankruptcy filing. Source: Board of Governors H.8, H.15, and H.4.1, BLS, and NBER, via FRED (TOTLL, BAA10Y, UNRATE,
WALCL, USREC).
:::
