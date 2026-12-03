```{python}
pay, rec = fred("PAYEMS"), fred("USREC")
starts = rec[(rec == 1) & (rec.shift(1) == 0)].index
peaks = [d - pd.DateOffset(months=1) for d in starts if d.year >= 1946]   # NBER peak = month before USREC turns on
peaks = [p for p in peaks if p != pd.Timestamp("1981-07-01")]             # 1980 and 1981 as one episode
H = 84

def path(peak):
    s = pay.loc[peak:peak + pd.DateOffset(months=H)] / pay[peak] * 100 - 100
    s.index = range(len(s))
    return s

fig = go.Figure()
for i, p in enumerate(x for x in peaks if x.year <= 2001):
    s = path(p)
    fig.add_scatter(x=s.index, y=s, mode="lines", line=dict(color=LIGHT, width=1.2),
                    name="1948-2001 recessions", legendgroup="old", showlegend=i == 0,
                    hovertemplate=f"{p:%b %Y} peak, month %{{x}}: %{{y:.1f}}%<extra></extra>")
for p, color, label in [(pd.Timestamp("2007-12-01"), TEAL, "December 2007 peak"),
                        (pd.Timestamp("2020-02-01"), COPPER, "February 2020 peak")]:
    s = path(p)
    fig.add_scatter(x=s.index, y=s, mode="lines", line=dict(color=color, width=2.6), name=label,
                    hovertemplate=f"{label}, month %{{x}}: %{{y:.1f}}%<extra></extra>")
    low = s.idxmin()
    back = (s.loc[low:] >= 0).idxmax()
    fig.add_annotation(x=low, y=s[low], text=f"{s[low]:.1f}%", showarrow=True, arrowhead=0, ax=28, ay=14,
                       font=dict(size=12, color=color))
    fig.add_annotation(x=back, y=0, text=f"recovered in<br>{back} months", showarrow=True, arrowhead=0,
                       ax=0, ay=-38, font=dict(size=12, color=color), bgcolor="rgba(255,255,255,0.85)")
fig.add_hline(y=0, line=dict(color=INK, width=1))
house_style(fig, 460)
fig.update_layout(hovermode="closest", margin=dict(t=20), legend=dict(y=-0.25, yanchor="top", entrywidth=0.333, entrywidthmode="fraction"))
fig.update_xaxes(title="Months since the business-cycle peak", dtick=12, range=[0, H])
fig.update_yaxes(title="Payrolls vs. peak", ticksuffix="%", range=[-16, 6])
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Jobs came back far faster after 2020 than after 2007.** [Jobs lost and regained after two recessions]{.fig-sub} Payrolls took 77 months to regain their December 2007
level but only 28 months to regain their February 2020 level, even though the 2020 fall was more than twice as deep.
Pale lines are the ten recessions from 1948 to 2001, with 1980 and 1981 drawn as one episode; the 1945 demobilization is
excluded. Source: BLS via FRED (PAYEMS); NBER via FRED (USREC).
:::
