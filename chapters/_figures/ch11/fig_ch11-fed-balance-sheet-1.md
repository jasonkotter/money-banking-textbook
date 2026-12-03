```{python}
#| output: asis
week = fred("WALCL").index[-1]
v = {s: fred(s).loc[week] / 1e6 for s in   # millions -> trillions
     ["WALCL", "TREAST", "WSHOMCB", "WLCFLL", "WLFN", "WRBWFRBL", "WDTGAL", "WLRRAL",
      "RESPPLLOPNWW", "WCTCL"]}
total = v["WALCL"]
left = [("Treasury securities", v["TREAST"]),
        ("Mortgage-backed securities", v["WSHOMCB"]),
        ("Loans", v["WLCFLL"]),
        ("Other assets", total - v["TREAST"] - v["WSHOMCB"] - v["WLCFLL"])]
right = [("Reserve balances (banks)", v["WRBWFRBL"]),
         ("Federal Reserve notes", v["WLFN"]),
         ("Treasury General Account", v["WDTGAL"]),
         ("Reverse repos (mostly foreign official)", v["WLRRAL"]),
         ("Other liabilities, net*", total - v["WLFN"] - v["WRBWFRBL"] - v["WDTGAL"] - v["WLRRAL"] - v["WCTCL"]),
         ("Capital", v["WCTCL"])]

def rows(items):
    return "".join(f'<div class="row"><span>{k}</span><span>&#36;{x:,.2f}T '
                   f'<small style="color:#687070">({x / total:.1%})</small></span></div>' for k, x in items)

tot = f'<div class="row total"><span>Total</span><span>&#36;{total:,.2f}T</span></div>'
fence = "`" * 3   # raw-HTML fence for Quarto
print(f"""
{fence}{{=html}}
<div class="taccts"><div class="tacct" style="max-width:720px">
<h5>The Federal Reserve, {week:%B} {week.day}, {week.year}</h5>
<div class="cols"><div><div class="hd">Assets</div>{rows(left)}{tot}</div>
<div><div class="hd">Liabilities &amp; capital</div>{rows(right)}{tot}</div></div>
</div></div>
<p class="fig-caption"><b>Figure @@N@@. The Fed holds securities and owes reserves and currency.</b> <span class="fig-sub">The Federal Reserve's balance sheet, {week:%B} {week.day}, {week.year}</span>
Securities are {(v["TREAST"] + v["WSHOMCB"]) / total:.0%} of the Fed's assets, and banks' reserves and paper currency fund
{(v["WRBWFRBL"] + v["WLFN"]) / total:.0%} of its balance sheet. Trillions of dollars; shares of total assets in parentheses.
*Net of the &#36;{-v["RESPPLLOPNWW"]:,.2f} trillion deferred asset (Section 5). Every line is a Wednesday level, so both
sides use the same date. Source: Board of Governors H.4.1 via FRED (WALCL, TREAST, WSHOMCB, WLCFLL, WLFN,
WRBWFRBL, WDTGAL, WLRRAL, RESPPLLOPNWW, WCTCL).</p>
{fence}
""")
```
