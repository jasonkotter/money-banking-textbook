```{python}
def repricing(cert, date):
    """Shares of total assets that mature or reprice within a year, from the call report."""
    r = bank(cert).loc[date].fillna(0)
    assets = r[["LNRS3LES", "LNRS3T12", "LNOT3LES", "LNOT3T12", "SCNM3LES", "SCNM3T12",
                "SCPT3LES", "SCPT3T12", "CHBAL", "FREPO"]].sum()
    liabs = ((r["DEP"] - r["NTRTIME"])                                   # deposits other than time deposits
             + r[["CD3LESS", "CD3T12S", "CD3LES", "CD3T12"]].sum()       # time deposits within a year
             + r["FREPP"] + r["OTBFH1L"] + r["OTBOT1L"])                 # repos, FHLB and other borrowing
    return assets / r["ASSET"] * 100, liabs / r["ASSET"] * 100

banks = [("Bank of Utah", 17159, "2026-06-30"), ("Zions", 2270, "2026-06-30"),
         ("SVB (Dec 2022)", 24735, "2022-12-31")]
fig = go.Figure()
for i, (label, cert, date) in enumerate(banks):
    a, l = repricing(cert, date)
    vis = i == 0
    rows = ["Assets", "Liabilities and equity"]
    fig.add_bar(y=rows, x=[a, l], orientation="h", name="Resets within a year", marker_color=TEAL, visible=vis,
                text=[f"{a:.0f}%", f"{l:.0f}%"], textposition="inside", insidetextanchor="middle",
                hovertemplate="%{y}: %{x:.1f}% of assets reset within a year<extra></extra>")
    fig.add_bar(y=rows, x=[100 - a, 100 - l], orientation="h", name="Later", marker_color=LIGHT,
                visible=vis, hovertemplate="%{y}: %{x:.1f}% later or never<extra></extra>")
    fig.add_scatter(x=[a, l], y=[0.5, 0.5], mode="lines", line=dict(color=COPPER, width=3), visible=vis,
                    showlegend=False, hoverinfo="skip", yaxis="y2")
    fig.add_scatter(x=[(a + l) / 2], y=[0.5], mode="text", text=[f"<b>One-year gap: {a - l:.1f}% of assets</b>"],
                    textposition="top center", textfont=dict(color=INK, size=13), visible=vis,
                    showlegend=False, hoverinfo="skip", yaxis="y2")
buttons = [dict(label=label, method="update", args=[{"visible": [j // 4 == i for j in range(4 * len(banks))]}])
           for i, (label, _, _) in enumerate(banks)]
house_style(fig, 340)
fig.update_layout(barmode="stack", hovermode="closest", bargap=0.45, margin=dict(t=60, b=40, l=170),
                  legend=dict(y=-0.3, yanchor="top"),
                  yaxis2=dict(overlaying="y", range=[0, 1], visible=False),
                  updatemenus=[dict(buttons=buttons, direction="right", type="buttons", x=0, y=1.25,
                                    xanchor="left", showactive=True)])
fig.update_xaxes(ticksuffix="%", range=[0, 100], title="Share of total assets")
fig.update_yaxes(autorange="reversed")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Deposits reprice within a year; most loans and bonds do not.** [Where the repricing gap comes from]{.fig-sub} Almost all deposits reset within a year, while most loans
and bonds do not, so the one-year gap is negative. Bank of Utah and Zions at June 30, 2026; SVB at December 31, 2022. Use the buttons to compare. Within a year,
assets: loans and securities maturing or repricing within a year, cash, fed funds sold, and reverse repos;
liabilities: non-time deposits, time deposits, repos, and borrowings maturing within a year (mortgage-backed
securities reported by expected life are left out). Source: FDIC BankFind call reports, certs 17159, 2270, and
24735; accessed 2026-10-19. Our computation of the one-year repricing gap.
:::
