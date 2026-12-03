```{python}
ts = fred("T10Y2Y").dropna().loc["1976-06-01":]
# the 2022-2024 inversion: when it ended, and whether a recession has begun since (NBER dates lag)
neg = ts.loc["2022":"2024"]
inv_end = neg[neg < 0].index[-1]
rec = fred("USREC").dropna()
after = rec.loc[inv_end:]
rec_start = after[after == 1].index.min() if (after == 1).any() else None
if rec_start is None:
    aftermath = f"had not been followed by one as of {rec.index[-1]:%B %Y}, the latest month of recession dates"
else:
    aftermath = f"was followed by the recession that began in {rec_start:%B %Y}"
inversions = ["1978-08", "1980-09", "1988-12", "1990-03", "1998-05", "2000-02", "2005-12", "2019-08",
              "2022-04", "2022-07"]   # starts of each inversion, from the inversions table
fig = go.Figure()
fig.add_scatter(x=ts.index, y=ts.clip(upper=0), mode="lines", line=dict(width=0), fill="tozeroy",
                fillcolor="rgba(192,120,73,0.5)", hoverinfo="skip", showlegend=False)
fig.add_scatter(x=ts.index, y=ts, mode="lines", line=dict(color=TEAL, width=1.2), name="10-year minus 2-year",
                hovertemplate="%{y:.2f} points<extra></extra>")
recession_bands(fig, "1976-06-01")
fig.add_hline(y=0, line=dict(color=INK, width=1))
for m in inversions:
    fig.add_annotation(x=pd.Timestamp(m + "-15"), y=-2.9, text="▲", showarrow=False,
                       font=dict(size=10, color=COPPER), hovertext=f"Inversion began {m}")
fig.add_annotation(x=pd.Timestamp("1976-06-01"), y=-2.9, text="inversion starts", showarrow=False,
                   xanchor="left", yanchor="bottom", yshift=8, font=dict(size=11, color=COPPER))
house_style(fig, 460)
fig.update_layout(showlegend=False, margin=dict(t=20))
fig.update_yaxes(title="Percentage points", range=[-3.1, 3.2])
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. The term spread inverted before every recession since 1976.** [The term spread and recessions, since 1976]{.fig-sub} The term spread turned negative before each recession
since 1976. Its longest inversion, from 2022 to `{python} f"{inv_end.year}"`, `{python} aftermath`. Copper fill marks inversions;
triangles mark the start of each inversion in the table below. Shaded bands are recessions. Source: FRED (T10Y2Y, USREC).
:::
