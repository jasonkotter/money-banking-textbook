```{python}
rows = [("Bitcoin", 3, 7, COPPER, "3–7: too small to see"), ("Visa, 2025 average", 0, 8_000, TEAL, "about 8,000"),
        ("Visa, capacity", 0, 65_000, LIGHT, "more than 65,000")]
fig = go.Figure()
for name, lo, hi, color, label in rows:
    fig.add_bar(y=[name], x=[hi - lo], base=[lo], orientation="h", marker_color=color, width=0.55,
                hovertemplate=f"{name}: {label.split(':')[0]} per second<extra></extra>", showlegend=False)
    fig.add_annotation(y=name, x=hi, text=label,
                       showarrow=False, xanchor="left", xshift=6, font=dict(size=13, color=INK))
house_style(fig, 300)
fig.update_layout(hovermode="closest", margin=dict(t=20, r=40, l=120))
fig.update_xaxes(title="Transactions per second", range=[0, 78_000], tickformat=",")
fig.update_yaxes(autorange="reversed")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Visa handles thousands of transactions a second; Bitcoin handles a handful.** [Transactions per second: Bitcoin versus Visa]{.fig-sub} Bitcoin processes roughly 3 to 7 transactions
per second; Visa averaged about 8,000 a second in fiscal 2025 and can handle more than 65,000. Approximate; varies with network
conditions.
:::
