```{python}
# Successive published estimates, from ALFRED (FRED's archive of past vintages), cached by
# data_scripts/fetch_vintages.py. Each row of a file is one value and the real-time period
# during which it was the published number.
import json
ALFRED = DATA.parent / "alfred"
ALFRED_LOG = json.loads((ALFRED / "_manifest.json").read_text(encoding="utf-8"))

def alfred(name):
    return pd.read_csv(ALFRED / f"{name}.csv", parse_dates=["date", "realtime_start"])

def as_of(df, obs, vintage):
    """The value of observation `obs` that was published on date `vintage`."""
    rows = df[(df["date"] == obs) & (df["realtime_start"] <= vintage)]
    return rows.sort_values("realtime_start")["value"].iloc[-1]

def by_vintage(df, obs, f):
    """f(value as of each vintage) for every vintage in which `obs` was published or revised."""
    vintages = df.loc[df["date"] == obs, "realtime_start"].sort_values()
    return pd.Series([f(df, v) for v in vintages], index=vintages)

def jobs_gain(name, month):
    df = alfred(name)
    prev = pd.Timestamp(month) - pd.DateOffset(months=1)
    s = by_vintage(df, pd.Timestamp(month), lambda d, v: as_of(d, pd.Timestamp(month), v) - as_of(d, prev, v))
    return s[s.ne(s.shift())]                               # keep vintages that changed the number

def label(i, v, last):
    names = ["First<br>release", "1st<br>revision", "2nd<br>revision"]
    text = names[i] if i < 3 else f"{v:%b. %Y}<br>benchmark" if v.month == 2 else f"Revised<br>{v:%b. %Y}"
    return text + ("<br>(current)" if last and i >= 3 else "")

jan23 = jobs_gain("PAYEMS_2022-12-01_2023-01-01", "2023-01-01")
jan26 = jobs_gain("PAYEMS_2025-12-01_2026-01-01", "2026-01-01")
fig = make_subplots(rows=1, cols=2, horizontal_spacing=0.1, column_widths=[len(jan23), max(len(jan26), 3)],
                    subplot_titles=("(a) January 2023 gain", "(b) January 2026 gain"))
for col, s, color in [(1, jan23, TEAL), (2, jan26, COPPER)]:
    fig.add_bar(x=[label(i, v, i == len(s) - 1) for i, v in enumerate(s.index)], y=s.values,
                marker_color=color, text=[f"{v:,.0f}k" for v in s.values], textposition="outside",
                customdata=[f"{v:%B} {v.day}, {v.year}" for v in s.index],
                hovertemplate="Published %{customdata}: %{y:,.0f} thousand<extra></extra>", row=1, col=col)
house_style(fig, 460)
fig.update_layout(showlegend=False, hovermode="closest", margin=dict(t=60, b=10))
fig.update_yaxes(title="Reported change (thousands of jobs)", range=[0, 600], row=1, col=1)
fig.update_yaxes(range=[0, 600], row=1, col=2)
fig.update_xaxes(tickfont_size=10.5, tickangle=0, tickmode="linear", dtick=1)
fig.show()
```

```{python}
#| output: asis
gdp = alfred("GDPC1_2025-07-01_2025-10-01")
q3, q4 = pd.Timestamp("2025-07-01"), pd.Timestamp("2025-10-01")
growth = by_vintage(gdp, q4, lambda d, v: ((as_of(d, q4, v) / as_of(d, q3, v)) ** 4 - 1) * 100)
names = ["Advance", "Second", "Third"]
rows = [f"| {names[i] if i < 3 else ('Annual update' if v.month == 9 else 'Later revision')} | {v:%B %Y} | {g:.1f}% |"
        for i, (v, g) in enumerate(growth.items())]
print("\n| Estimate | Released | Q4 2025 real GDP growth (annualized) |\n|---|---|---|\n" + "\n".join(rows) + "\n")
fetched = max(v["fetched_utc"][:10] for v in ALFRED_LOG.values())
```

::: {.fig-caption}
**Figure @@N@@. The first jobs number is only an estimate.** [How a jobs number changes after it is published]{.fig-sub} The January 2023 jobs gain, first reported
as `{python} f"{jan23.iloc[0]:,.0f},000"`, stood at `{python} f"{jan23.iloc[-1]:,.0f},000"` in the estimate published
`{python} f"{jan23.index[-1]:%B %Y}"`. Each bar is a published estimate; hover for its release date. The table shows the same pattern
for real GDP growth in the fourth quarter of 2025, computed from each vintage's real GDP levels. Source: BLS and BEA via ALFRED
(vintages of PAYEMS and GDPC1), fetched `{python} fetched`.
:::
