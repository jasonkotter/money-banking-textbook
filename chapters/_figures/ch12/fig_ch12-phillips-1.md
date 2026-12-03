```{python}
u = monthly(fred("UNRATE"))
core = yoy("PCEPILFE")
df = pd.concat([u.rename("u"), core.rename("pi")], axis=1).dropna().loc["1960-01-01":]
CAP = 11   # unemployment above 11% (April-June 2020) is drawn at the edge of the axis
decades = [1960, 1970, 1980, 1990, 2000, 2010, 2020]
discussed = {1960, 1970, 2010}   # the decades the text discusses, in the accent color

fig = make_subplots(rows=4, cols=2, horizontal_spacing=0.08, vertical_spacing=0.07,
                    subplot_titles=[f"{d}s" for d in decades] + ["Decade means"])
means = []
for k, dec in enumerate(decades):
    r, c = k // 2 + 1, k % 2 + 1
    d = df.loc[f"{dec}":f"{dec + 9}"]
    color = COPPER if dec in discussed else TEAL
    capped = d["u"] > CAP
    fig.add_scatter(x=d["u"].clip(upper=CAP), y=d["pi"], mode="lines+markers" if dec == 1960 else "markers",
                    line=dict(color=color, width=1), marker=dict(color=color, size=5, opacity=0.6,
                    symbol=["triangle-right" if x else "circle" for x in capped]),
                    customdata=d["u"], text=d.index.strftime("%b %Y"), showlegend=False,
                    hovertemplate="%{text}: unemployment %{customdata:.1f}%, core inflation %{y:.1f}%<extra></extra>",
                    row=r, col=c)
    m = d.mean()
    means.append((dec, m["u"], m["pi"]))
    fig.add_scatter(x=[m["u"]], y=[m["pi"]], mode="markers", showlegend=False,
                    marker=dict(symbol="diamond", size=11, color=INK, line=dict(color="white", width=1)),
                    hovertemplate=f"{dec}s mean: unemployment %{{x:.1f}}%, core inflation %{{y:.1f}}%<extra></extra>",
                    row=r, col=c)
    if capped.any():
        d0 = d["u"].idxmax()
        fig.add_annotation(x=CAP, y=d.loc[d0, "pi"], text=f"{d0:%b. %Y}: {d.loc[d0, 'u']:.1f}%", ax=-10, ay=-80,
                           xanchor="right", arrowcolor=GRAY, font=dict(size=10, color=GRAY), row=r, col=c)

mu = pd.DataFrame(means, columns=["dec", "u", "pi"])
fig.add_scatter(x=mu["u"], y=mu["pi"], mode="lines+markers+text", text=[f"{d}s" for d in mu["dec"]],
                textposition=["middle left", "top center", "bottom center", "top center", "bottom center",
                              "middle right", "middle left"],
                textfont=dict(size=10), line=dict(color=GRAY, width=1),
                marker=dict(symbol="diamond", size=9, color=INK), showlegend=False,
                hovertemplate="unemployment %{x:.1f}%, core inflation %{y:.1f}%<extra></extra>", row=4, col=2)

house_style(fig, 1100)
fig.update_layout(hovermode="closest", margin=dict(t=40))
fig.update_xaxes(range=[2.8, CAP + 0.3], dtick=2)
fig.update_yaxes(range=[0, 10.8], dtick=2)
fig.update_xaxes(range=[3.4, 8], dtick=1, row=4, col=2)   # the means panel zooms in
fig.update_yaxes(range=[1, 6.6], dtick=1, row=4, col=2)
for r in range(1, 5):
    fig.update_yaxes(title_text="Core inflation (%)", title_font=dict(size=12), row=r, col=1)
fig.update_xaxes(title_text="Unemployment rate (%)", title_font=dict(size=12), row=4, col=1)
fig.update_xaxes(title_text="Unemployment rate (%)", title_font=dict(size=12), row=4, col=2)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. The Phillips curve looked like a menu, then broke, then went flat.** [The Phillips curve, decade by decade]{.fig-sub} The 1960s looked like a menu, the 1970s broke it, and the
2010s were flat. Each dot is one month: the unemployment rate against core PCE inflation over the previous 12 months,
on the same axes in all seven decade panels. The 1960s dots are connected in time order; the decades discussed in the
text are in copper. Diamonds mark each decade's average, and the last panel connects them on a closer scale.
Unemployment above 11% (April and May 2020) is drawn at the edge of the axis as a triangle. Source: BLS and BEA via
FRED (UNRATE, PCEPILFE).
:::
