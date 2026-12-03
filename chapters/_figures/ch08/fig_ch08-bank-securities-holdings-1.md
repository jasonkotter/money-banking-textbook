```{python}
parts = [("TMBACBW027SBOG", "Agency MBS"), ("TNMACBW027SBOG", "Treasury and agency debt"),
         ("ONMACBW027SBOG", "Other non-MBS (mostly municipal)"), ("OMBACBW027SBOG", "Private-label MBS")]
h8 = pd.concat({name: fred(sid) for sid, name in parts} | {"Total": fred("SBCACBW027SBOG")}, axis=1).dropna() / 1000
weeks = h8.loc["2009":].index[::4]                 # weeks every series reports, about monthly steps
last = h8.index[-1]

def bars(week):
    v = h8.loc[week].drop("Total")                 # trillions of dollars
    pct = v / h8.loc[week, "Total"] * 100
    return go.Bar(y=v.index, x=v, orientation="h", marker_color=[TEAL, LIGHT, LIGHT, LIGHT],
                  text=[f"&#36;{a:.2f}T ({p:.1f}%)" for a, p in zip(v, pct)], textposition="outside",
                  cliponaxis=False, hovertemplate="%{y}: &#36;%{x:.2f} trillion<extra></extra>")

steps = list(weeks) + ([last] if last not in weeks else [])
fig = go.Figure(data=[bars(last)], frames=[go.Frame(data=[bars(w)], name=f"{w:%Y-%m-%d}") for w in steps])
house_style(fig, 380)
fig.update_layout(hovermode="closest", showlegend=False, margin=dict(t=20, r=130, l=270),
                  sliders=[dict(active=len(steps) - 1, currentvalue=dict(prefix="Week of "), pad=dict(t=50),
                                steps=[dict(method="animate", label=f"{w:%Y-%m-%d}",
                                            args=[[f"{w:%Y-%m-%d}"], dict(mode="immediate", frame=dict(duration=0, redraw=True))])
                                       for w in steps])])
fig.update_xaxes(title="Trillions of dollars", tickprefix="$", range=[0, 4.0])
fig.update_yaxes(autorange="reversed")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Banks hold mostly agency mortgage-backed securities and Treasuries.** [What banks hold in their securities portfolios]{.fig-sub} Agency mortgage-backed securities and Treasury
and agency debt make up more than four-fifths of bank securities; private-label MBS are a sliver. Percentages are
shares of total securities; the chart opens on the latest week, and the slider steps back to 2009. All U.S.
commercial banks, seasonally adjusted. Source: Board of Governors, H.8, via FRED (TMBACBW027SBOG, TNMACBW027SBOG,
ONMACBW027SBOG, OMBACBW027SBOG, SBCACBW027SBOG), accessed 2026-10-19.
:::
