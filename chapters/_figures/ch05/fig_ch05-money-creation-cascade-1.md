```{python}
injection, rounds = 100_000, 40
ratios = [0.05, 0.10, 0.20, 0.25, 0.50]

def title(rr):
    return f"Reserve ratio {rr:.0%}: &#36;100,000 of reserves supports &#36;{injection / rr:,.0f}"  # &#36; = "$" (a bare $ reads as math)

fig = go.Figure()
for rr in ratios:
    new = [injection * (1 - rr) ** k for k in range(rounds)]
    running = pd.Series(new).cumsum()
    fig.add_bar(x=list(range(1, rounds + 1)), y=new, visible=(rr == 0.10), marker_color=TEAL,
                customdata=running, name=f"{rr:.0%}",
                hovertemplate="Round %{x}<br>New deposits: &#36;%{y:,.0f}"
                              "<br>Running total: &#36;%{customdata:,.0f}<extra></extra>")
steps = [dict(method="update", label=f"{rr:.0%}",
              args=[{"visible": [r == rr for r in ratios]}, {"title.text": title(rr)}])
         for rr in ratios]
house_style(fig, 460)
fig.update_layout(hovermode="closest", showlegend=False, bargap=0.15,
                  title=dict(text=title(0.10), font_size=15),
                  sliders=[dict(active=1, steps=steps, pad=dict(t=50),
                                currentvalue=dict(prefix="Reserve ratio: "))])
fig.update_xaxes(title="Round of lending and redepositing")
fig.update_yaxes(tickprefix="$", tickformat=",.0f", title="New deposits in the round")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. With fractional reserves, one injection supports round after round of lending.** [Fractional-reserve banking and the money-creation chain]{.fig-sub} A reserve injection
supports round after round of lending and redepositing when banks hold only a fraction of
deposits as reserves. Move the slider to change the reserve ratio; hover over a bar for the
running total.
:::
