```{python}
#| output: asis
week = fred("TLAACBW027SBOG").index[-1]
v = {s: fred(s).loc[week] / 1000 for s in   # billions -> trillions
     ["TLAACBW027SBOG", "TLBACBW027SBOG", "TOTLL", "SBCACBW027SBOG",
      "CASACBW027SBOG", "DPSACBW027SBOG"]}
assets, liabs = v["TLAACBW027SBOG"], v["TLBACBW027SBOG"]
left = [("Loans and leases", v["TOTLL"]),
        ("Securities", v["SBCACBW027SBOG"]),
        ("Cash assets", v["CASACBW027SBOG"]),
        ("Other assets", assets - v["TOTLL"] - v["SBCACBW027SBOG"] - v["CASACBW027SBOG"])]
right = [("Deposits", v["DPSACBW027SBOG"]),
         ("Other liabilities", liabs - v["DPSACBW027SBOG"]),
         ("Equity (residual)", assets - liabs)]

def rows(items):
    return "".join(f'<div class="row"><span>{k}</span><span>&#36;{x:,.1f}T</span></div>' for k, x in items)

total = f'<div class="row total"><span>Total</span><span>&#36;{assets:,.1f}T</span></div>'
fence = "`" * 3   # raw-HTML fence for Quarto
print(f"""
{fence}{{=html}}
<div class="taccts"><div class="tacct" style="max-width:520px">
<h5>All U.S. commercial banks, week of {week:%B} {week.day}, {week.year}</h5>
<div class="cols"><div><div class="hd">Assets</div>{rows(left)}{total}</div>
<div><div class="hd">Liabilities &amp; equity</div>{rows(right)}{total}</div></div>
</div></div>
<p class="fig-caption"><b>Figure @@N@@(a).</b> The aggregate balance sheet in T-account form, trillions of dollars. Source: Federal Reserve H.8 via FRED, seasonally adjusted.</p>
{fence}
""")
```

```{python}
ratio = fred("CASACBW027SBOG") / fred("DPSACBW027SBOG") * 100
fig = go.Figure(go.Scatter(x=ratio.index, y=ratio, mode="lines", line=dict(color=TEAL, width=2),
                           name="Cash assets ÷ deposits", hovertemplate="%{y:.1f}%<extra></extra>"))
recession_bands(fig, "1973-01-01")
house_style(fig, 440)
fig.update_layout(title=dict(text="(b) Cash assets per dollar of deposits, U.S. commercial banks", font_size=15, y=0.97),
                  showlegend=False, margin=dict(t=60))
fig.update_yaxes(ticksuffix="%", rangemode="tozero")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Deposits fund most of the U.S. banking system.** U.S. banks fund about 84% of
their liabilities with deposits and hold about 16 cents of cash for every dollar of deposits.
Shaded bands are recessions. Source: Federal Reserve H.8 via FRED.
:::
