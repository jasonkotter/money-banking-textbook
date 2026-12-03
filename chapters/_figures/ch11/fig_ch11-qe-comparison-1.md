```{python}
held = (fred("TREAST") + fred("WSHOMCB")) / 1e6        # Treasuries + MBS, millions -> trillions
fig = go.Figure()
paths = {}
for start, label, color in [("2008-09-10", "Since Sept. 10, 2008 (financial crisis)", TEAL),
                            ("2020-03-11", "Since Mar. 11, 2020 (COVID)", COPPER)]:
    s = held.loc[start:] - held[start]
    months = (s.index - pd.Timestamp(start)).days / 30.4375
    s = s[months <= 75]
    months = months[months <= 75]
    paths[start] = s
    fig.add_scatter(x=months, y=s, mode="lines", line=dict(color=color, width=2.4), name=label,
                    customdata=s.index.strftime("%b %d, %Y"),
                    hovertemplate="%{customdata}: +$%{y:.2f}T<extra></extra>")

for start, date, ax, ay in [("2020-03-11", "2020-06-10", 60, 22), ("2008-09-10", "2014-10-29", -10, -32)]:
    m = (pd.Timestamp(date) - pd.Timestamp(start)).days / 30.4375
    v = paths[start][date]
    fig.add_annotation(x=m, y=v, text=f"+${v:.1f}T by {pd.Timestamp(date):%b. %Y}", showarrow=True, arrowhead=0,
                       ax=ax, ay=ay, font=dict(size=12), xanchor="left" if ax > 0 else "right")
pk = paths["2020-03-11"].idxmax()
fig.add_annotation(x=(pk - pd.Timestamp("2020-03-11")).days / 30.4375, y=paths["2020-03-11"][pk],
                   text=f"{pk:%b. %Y} peak, then QT", showarrow=True, arrowhead=0, ax=0, ay=-28, font=dict(size=12))
house_style(fig, 440)
fig.update_layout(hovermode="closest", margin=dict(t=20), legend=dict(y=-0.25, yanchor="top", entrywidth=0.5, entrywidthmode="fraction"))
fig.update_xaxes(title="Months since start", dtick=12, range=[0, 76])
fig.update_yaxes(title="Change in holdings", tickprefix="$", ticksuffix="T", rangemode="tozero")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. In three months of 2020, the Fed bought more than in four years after Lehman.** [The pace of QE in two crises]{.fig-sub} COVID-era QE added \$2.1 trillion of Treasuries and mortgage-backed
securities in three months, more than the Fed bought in the four years after Lehman. The 2020 line peaks in April 2022
and then falls as quantitative tightening lets holdings run off. Source: Board of Governors H.4.1 via FRED (TREAST,
WSHOMCB).
:::
