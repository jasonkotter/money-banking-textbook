```{python}
A = "2017-10-04"
wed = lambda s: fred(s).loc[A:] / 1e6                       # H.4.1 Wednesday levels, millions -> trillions
lines = {"Total assets": wed("WALCL"),
         "Reserve balances": wed("WRBWFRBL"),
         "ON RRP": wed("WLRRAOL"),                            # reverse repos with "others": the ON RRP facility
         "Treasury General Account": wed("WDTGAL")}
rounds = [("Oct. 4, 2017 to Aug. 28, 2019", "2017-10-04", "2019-08-28"),
          ("June 1, 2022 to Dec. 3, 2025", "2022-06-01", "2025-12-03")]
end = lines["Total assets"].index[-1]

def level(s, d):
    """The last value on or before date d."""
    return s.loc[:d].iloc[-1]

fig = go.Figure()
for (name, s), color, width in zip(lines.items(), [TEAL, COPPER, INDIGO, GRAY], [3.2, 2.2, 2.2, 1.8]):
    s = s.loc[:end]
    fig.add_scatter(x=s.index, y=s, mode="lines", name=name, line=dict(color=color, width=width),
                    hovertemplate=f"{name}: $%{{y:.2f}}T<extra></extra>")
for _, a, b in rounds:
    fig.add_vrect(x0=a, x1=b, fillcolor="#CEC7B7", opacity=0.22, line_width=0, layer="below")
    mid = pd.Timestamp(a) + (pd.Timestamp(b) - pd.Timestamp(a)) / 2
    fig.add_annotation(x=mid, y=1, yref="paper", text="QT", showarrow=False, yanchor="top",
                       font=dict(size=12, color=GRAY))
for d, ax, ay in [("2019-09-18", 10, 30), ("2025-10-29", -10, 30)]:
    s = lines["Reserve balances"]
    fig.add_annotation(x=s.loc[:d].index[-1], y=level(s, d), text=f"${level(s, d):.2f}T", ax=ax, ay=ay,
                       arrowcolor=GRAY, font=dict(size=12))
rrp = fred("RRPONTSYD") / 1e3                               # daily, billions -> trillions; peak label only
fig.add_annotation(x=rrp.idxmax(), y=level(lines["ON RRP"], rrp.idxmax()), text=f"daily peak ${rrp.max():.2f}T", ax=45, ay=-25,
                   arrowcolor=GRAY, font=dict(size=12))
house_style(fig, 480)
fig.update_layout(hovermode="x unified", margin=dict(t=20),
                  legend=dict(y=-0.12, yanchor="top", entrywidth=190, entrywidthmode="pixels"))
fig.update_yaxes(title="Trillions of dollars", tickprefix="$", ticksuffix="T", rangemode="tozero")
fig.update_xaxes(range=[A, end])
fig.show()
```

```{python}
#| output: asis
# Same-day bridge: change in assets = change in liabilities + change in capital, every account a Wednesday level.
named = {"Reserves": "WRBWFRBL", "ON RRP": "WLRRAOL", "Foreign official reverse repos": "WLRRAFOIAL",
         "Federal Reserve notes": "WLFN", "Treasury General Account": "WDTGAL",
         "Other liabilities and accrued dividends*": "WLAD"}

def delta(series_id, a, b):
    s = fred(series_id)
    return (s.loc[b] - s.loc[a]) / 1e6

def cell(x):
    return ("+" if x >= 0 else "&minus;") + (f"{abs(x):.3f}" if abs(x) < 0.01 else f"{abs(x):.2f}")

cols = {}
for name, a, b in rounds:
    parts = {k: delta(sid, a, b) for k, sid in named.items()}
    parts["Everything else**"] = delta("WLTLECL", a, b) + delta("WCTCL", a, b) - sum(parts.values())
    cols[name] = {"Total assets": delta("WALCL", a, b), **parts}
head = "".join(f"<th>{name}</th>" for name in cols)
body = "".join(f'<tr{" class=total" if k == "Total assets" else ""}><td>{k}</td>'
               + "".join(f"<td>{cell(c[k])}</td>" for c in cols.values()) + "</tr>"
               for k in next(iter(cols.values())))
fence = "`" * 3   # raw-HTML fence for Quarto
print(f"""
{fence}{{=html}}
<div class="ubpr" style="max-width:560px;margin:0 auto"><table>
<tr><th>Change between the Wednesdays, &#36; trillions</th>{head}</tr>
{body}
</table></div>
{fence}
""")
```

::: {.fig-caption}
**Figure @@N@@. In 2022–25, QT drained the reverse repo facility more than reserves.** [Where the shrinking came from: two rounds of QT]{.fig-sub} In 2017–2019 reserves fell slightly more than
total assets. In 2022–2025 assets fell \$2.38 trillion and reserves \$0.48 trillion, while ON RRP fell \$1.96 trillion.
Every line and table entry is a Wednesday level from the H.4.1 statement of condition, and the table lists the accounts
that complete each change, so the entries below total assets sum to it. Shading marks the runoff periods;
the ON RRP peak label is the daily high. \*Includes earnings remittances due to the Treasury, net of the Reserve Banks'
deferred asset (Section 5). \*\*Other deposits, deferred availability items, Treasury contributions to credit
facilities, and capital. Source: Board of Governors, H.4.1 statement of condition, Wednesday levels, via FRED (WALCL,
WRBWFRBL, WLRRAOL, WLRRAFOIAL, WLFN, WDTGAL, WLAD, WLTLECL, WCTCL); Federal Reserve Bank of New York via FRED
(RRPONTSYD, daily peak label).
:::
