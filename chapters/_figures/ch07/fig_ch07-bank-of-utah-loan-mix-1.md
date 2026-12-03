```{python}
date = pd.Timestamp("2026-06-30")
parts = [("LNRE", "Real estate", TEAL), ("LNCI", "Business", COPPER), ("LNAG", "Agricultural", INDIGO),
         ("LNCON", "Consumer", GOLD), ("LNMUNI", "State and local government", BLUE)]
names = {TARGET: "Bank of Utah", **PEERS}
shares = pd.DataFrame({names[c]: bank(c).loc[date, [p[0] for p in parts]] / bank(c).loc[date, "LNLSGR"] * 100
                       for c in names}).T
fig = go.Figure()
for code, label, color in parts:
    fig.add_bar(y=shares.index, x=shares[code], name=label, orientation="h", marker_color=color,
                marker_line=dict(color="white", width=1),
                hovertemplate="%{y}: %{x:.1f}% of loans<extra>" + label + "</extra>")
house_style(fig, 380)
fig.update_layout(barmode="stack", hovermode="closest", margin=dict(t=60, l=240))
fig.update_xaxes(ticksuffix="%", range=[0, 100], title="Share of total loans, June 30, 2026")
fig.update_yaxes(autorange="reversed")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Government lending sets Bank of Utah apart from its peers.** [Bank of Utah's loan mix against its peers]{.fig-sub} More than a quarter of Bank of Utah's loans go to
state and local governments, a category its regional peers barely hold. Categories overlap little but do not
sum to exactly 100 percent; the remainder is other loans. Source: FDIC BankFind call reports, June 30, 2026
(LNRE, LNCI, LNAG, LNCON, LNMUNI, LNLSGR).
:::
