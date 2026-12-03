```{python}
# SIFMA Research Quarterly: Fixed Income Outstanding, 3Q25, trillions of dollars (typed from the report;
# not yet cached as a data file, see V-ch08-004).
outstanding = pd.Series({"Treasury": 29.7, "Corporate": 11.5, "Municipal": 4.4,
                         "Federal agency": 2.0, "Commercial paper": 1.3})
share = outstanding / outstanding.sum() * 100
fig = go.Figure(go.Bar(y=outstanding.index, x=outstanding, orientation="h",
                       marker_color=[TEAL] + [LIGHT] * 4,
                       text=[f"&#36;{v:.1f}T ({s:.0f}%)" for v, s in zip(outstanding, share)],
                       textposition="outside", cliponaxis=False,
                       hovertemplate="%{y}: &#36;%{x:.1f} trillion<extra></extra>"))
house_style(fig, 320)
fig.update_layout(hovermode="closest", showlegend=False, margin=dict(t=20, r=110, l=130))
fig.update_xaxes(title="Trillions of dollars outstanding, 2025 Q3", tickprefix="$", range=[0, 40])
fig.update_yaxes(autorange="reversed")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Treasuries are the largest part of the U.S. bond market.** [What the U.S. bond market is made of, excluding mortgage- and asset-backed securities]{.fig-sub} Excluding mortgage- and asset-backed securities,
Treasuries make up about 60% of U.S. bonds outstanding, more than corporate, municipal, and agency debt
combined. Source: SIFMA Research Quarterly: Fixed Income Outstanding, 3Q25, accessed 2026-10-19. Excludes
mortgage- and asset-backed securities.
:::
