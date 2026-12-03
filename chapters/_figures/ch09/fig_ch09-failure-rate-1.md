```{python}
# Failures as a percent of the commercial banks in business when the year began
import numpy as np
hist = pd.read_csv(HISTORY / "bank_failures_long_run.csv").set_index("year")
rate = hist["failure_rate_pct"].reindex(range(1800, 2026))
eras = [("Weber, state banks (to 1860)", rate.where(rate.index <= 1860), "#0E6268"),
        ("Census, suspensions (1864–1933)", rate.where((rate.index > 1860) & (rate.index < 1934)), TEAL),
        ("FDIC, failures and assistance (from 1934)", rate.where(rate.index >= 1934), "#7FB8BA")]
fig = go.Figure()
for name, s, color in eras:
    fig.add_bar(x=s.index, y=s, name=name, marker_color=color,
                customdata=hist.reindex(s.index)[["commercial_failures", "banks_at_start"]],
                hovertemplate="%{x}: %{y:.2f}% (%{customdata[0]:,.0f} of %{customdata[1]:,.0f} banks)<extra></extra>")
labels = [(1819, 0, -30), (1841, 0, -30), (1893, 0, -30), (1933, -45, 0), (1988, 0, -30), (2010, 0, -30)]
for x, ax, ay in labels:
    fig.add_annotation(x=x, y=rate[x], text=f"{x}: {rate[x]:.1f}%", ax=ax, ay=ay,
                       arrowcolor=GRAY, font=dict(size=12, color=INK))
# On a log axis Plotly places annotations by log10(y), so the buttons move them too
def axis(kind):
    args = {"yaxis.type": kind}
    args.update({"yaxis.autorange": True} if kind == "linear" else {"yaxis.range": [-2.5, 1.5]})
    for i, (x, _, _) in enumerate(labels):
        args[f"annotations[{i}].y"] = rate[x] if kind == "linear" else np.log10(rate[x])
    return args
house_style(fig, 460)
fig.update_layout(barmode="overlay", bargap=0, hovermode="closest", margin=dict(t=90),
                  updatemenus=[dict(type="buttons", direction="right", x=1, xanchor="right", y=1.18,
                                    buttons=[dict(label="Linear", method="relayout", args=[axis("linear")]),
                                             dict(label="Log", method="relayout", args=[axis("log")])])])
fig.update_yaxes(title="Percent of commercial banks", ticksuffix="%")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Before deposit insurance, failures or suspensions in a bad year reached 5 percent or more of banks.** [Share of U.S. commercial banks that failed each year, since 1800]{.fig-sub} In a bad year before
deposit insurance, failures or suspensions equaled 5% or more of the country's banks: in 1819, 1838, 1841, 1893,
and 1930-1932, and more than a fifth in 1933. Some suspended banks later reopened. From 1943 through 1979 the share averaged 0.03%, and even the worst years since, 1988 and 2010,
stayed near 2%. Each year's failures are divided by the commercial banks in business when the year began: Weber's
1 January count through 1860, the previous June's Census count from 1865 to 1933, and the previous December's FDIC
count after. Failures are defined as in Figure @@N:fig:ch09-bank-failures-1@@ (suspensions from 1864 to 1933). Years
with no count or no failure data are blank (1861-1864, 1874-1875). Use the Log button to compare the quiet years.
Source: as for Figure @@N:fig:ch09-bank-failures-1@@, with bank counts from Weber (2006), Table 2; U.S. Bureau of the
Census, *Historical Statistics*, series X 580 and X 687; and the FDIC BankFind summary. Built from
`site/data/history/bank_failures_long_run.csv`.
:::
