```{python}
cs = fred("BAA10Y").dropna().loc["1986-01-02":"2026-10-15"]
median = cs.median()
fig = go.Figure(go.Scatter(x=cs.index, y=cs, mode="lines", line=dict(color=TEAL, width=1.3),
                           name="Baa minus 10-year Treasury", hovertemplate="%{y:.2f} points<extra></extra>"))
recession_bands(fig, "1986-01-01")
fig.add_hline(y=median, line=dict(color=GRAY, width=1, dash="dash"),
              annotation_text=f"median {median:.2f}", annotation_position="bottom left")
for d, ax, ay in [("2002-10-09", 0, -28), ("2008-12-04", 0, -28), ("2011-09-27", -25, -55), ("2016-02-11", 0, -28), ("2020-03-23", 25, -55), ("2026-10-15", 0, -28)]:
    t = pd.Timestamp(d)
    fig.add_annotation(x=t, y=cs[t], text=f"{t.year}: {cs[t]:.2f}", ax=ax, ay=ay, arrowcolor=GRAY,
                       font=dict(size=11, color=INK))
house_style(fig, 460)
fig.update_layout(showlegend=False, margin=dict(t=30))
fig.update_yaxes(title="Percentage points", rangemode="tozero")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. The credit spread jumps in bad times.** [The Baa credit spread, since 1986]{.fig-sub} The credit spread rises most in bad times, more than tripling
from 2007 to 2008 and doubling in the two months to March 2020. Daily; the dashed line is the median over the whole
period. Shaded bands are recessions. Source: Moody's via FRED (BAA10Y); NBER via FRED (USREC).
:::
