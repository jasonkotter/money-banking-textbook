```{python}
# The two categories the story is about get color; the other two stay gray.
parts = [("CPIFABSL", "Food", LIGHT, "solid"), ("CUSR0000SASL2RS", "Other services", LIGHT, "dot"),
         ("CUSR0000SAH1", "Shelter", TEAL, "solid"), ("CPIENGSL", "Energy", COPPER, "solid")]
fig = go.Figure()
for sid, name, color, dash in parts:
    s = yoy(sid).loc["2020":]
    fig.add_scatter(x=s.index, y=s, name=name, line=dict(color=color, width=2.5, dash=dash),
                    hovertemplate="%{y:.1f}%")
house_style(fig, 440)
fig.update_layout(margin=dict(t=10))
fig.update_yaxes(ticksuffix="%")
label_lines(fig)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Energy drove the 2022 spike; shelter kept inflation high into 2023.** [Consumer price index by category,
% change on a year earlier]{.fig-sub} Energy drove inflation up in 2022 and then fell; shelter kept rising into
2023, which is why core inflation fell more slowly than headline. Each line is that category's own inflation
rate, not its weighted contribution to the total. Other services excludes rent of shelter.
Source: FRED (CPIENGSL, CPIFABSL, CUSR0000SAH1, CUSR0000SASL2RS).
:::
