```{python}
#| output: asis
# A timeline on a piecewise time scale: September-October 2008 is drawn about ten times wider per day.
import numpy as np
BREAKS = [("2007-08-01", 150), ("2008-09-01", 380), ("2008-11-01", 640), ("2009-06-01", 730)]
bd = np.array([pd.Timestamp(d).value for d, _ in BREAKS], dtype=float)
bx = np.array([x for _, x in BREAKS], dtype=float)
def X(d):
    return float(np.interp(pd.Timestamp(d).value, bd, bx))

LANES = ["Conduits and money funds", "Investment banks and insurers", "Commercial banks and the GSEs",
         "Government response"]
LANE_Y = [72, 152, 232, 312]
# (date, lane, label lines, label above or below the dot, text anchor)
EVENTS = [("2007-08-09", 0, ["BNP Paribas freezes funds;", "the run on ABCP begins"], "up", "start"),
          ("2008-09-16", 0, ["Reserve Primary Fund", "breaks the buck"], "up", "start"),
          ("2008-03-16", 1, ["Bear Stearns sold", "to JPMorgan Chase"], "up", "middle"),
          ("2008-09-15", 1, ["Lehman fails;", "Merrill sold"], "up", "end"),
          ("2008-09-16", 1, ["AIG: Fed lends", "$85 billion"], "down", "start"),
          ("2007-09-14", 2, ["Northern Rock", "turns to the BoE"], "up", "start"),
          ("2008-09-07", 2, ["Fannie and Freddie", "taken over"], "up", "end"),
          ("2008-09-25", 2, ["Washington Mutual", "fails"], "down", "start"),
          ("2008-09-19", 3, ["Money fund", "guarantee"], "up", "end"),
          ("2008-09-29", 3, ["House rejects", "the rescue"], "down", "end"),
          ("2008-10-03", 3, ["TARP", "enacted"], "up", "start"),
          ("2008-10-13", 3, ["Capital injections,", "FDIC guarantees"], "down", "start"),
          ("2009-05-07", 3, ["Stress-test", "results"], "up", "end")]

esc = lambda s: s.replace("&", "&amp;").replace("$", "&#36;")
svg = ['<div class="dg"><svg viewBox="0 0 740 470" role="img" aria-label="Timeline, August 2007 to May 2009, '
       'in four lanes, with September and October 2008 enlarged, and the Baa-Treasury spread beneath.">']
svg.append(f'<rect x="{X("2008-09-01")}" y="30" width="{X("2008-11-01") - X("2008-09-01")}" height="420" '
           'style="fill:#E2EEEC;opacity:.55"/>')
svg.append(f'<text class="ctr xs t-blue" x="{(X("2008-09-01") + X("2008-11-01")) / 2}" y="24">'
           'September and October 2008, enlarged</text>')
for name, y in zip(LANES, LANE_Y):
    svg.append(f'<line class="edge gray" x1="150" y1="{y}" x2="730" y2="{y}" style="stroke-width:1"/>')
    words = name.split(" and ")
    svg.append(f'<text class="b" x="4" y="{y - 2}" style="font-size:13px">{words[0]} and</text>'
               f'<text class="b" x="4" y="{y + 14}" style="font-size:13px">{words[1]}</text>'
               if len(words) == 2 else f'<text class="b" x="4" y="{y + 5}" style="font-size:13px">{name}</text>')
for d, lane, lines, pos, anchor in EVENTS:
    x, y = X(d), LANE_Y[lane]
    color = "blue" if lane == 3 else "orange"
    svg.append(f'<circle class="fill-{color}" cx="{x:.1f}" cy="{y}" r="6"/>')
    cls = {"start": "", "middle": "ctr ", "end": "end "}[anchor]
    dx = {"start": -4, "middle": 0, "end": 4}[anchor]
    ys = [y - 26, y - 12] if pos == "up" else [y + 22, y + 36]
    for yy, line in zip(ys, lines):
        svg.append(f'<text class="{cls}xs" x="{x + dx:.1f}" y="{yy}" style="fill:#333C3C">{esc(line)}</text>')

# the credit-spread strip, on the same time scale
s = fred("BAA10Y").loc["2007-08-01":"2009-05-31"].dropna()
lo, hi = 0, 7
ys = 430 - (s - lo) / (hi - lo) * 70
pts = " ".join(f"{X(d):.1f},{v:.1f}" for d, v in ys.items())
svg.append('<line class="edge gray" x1="150" y1="430" x2="730" y2="430" style="stroke-width:1"/>')
svg.append(f'<polyline points="{pts}" style="fill:none;stroke:#C07849;stroke-width:1.6"/>')
pk = s.idxmax()
svg.append(f'<text class="b" x="4" y="392" style="font-size:13px">Baa-Treasury</text>'
           f'<text class="b" x="4" y="408" style="font-size:13px">spread (points)</text>')
svg.append(f'<text class="xs" x="{X(s.index[0]) + 2:.1f}" y="{ys.iloc[0] - 6:.1f}" style="fill:#333C3C">{s.iloc[0]:.1f}</text>')
svg.append(f'<text class="xs end" x="{X(pk) - 4:.1f}" y="{ys[pk] - 6:.1f}" style="fill:#333C3C">peak {s[pk]:.2f}, {pk:%b. %Y}</text>')
for d, label in [("2007-08-01", "Aug. 2007"), ("2008-01-01", "Jan. 2008"), ("2008-09-01", "Sept. 1"),
                 ("2008-10-01", "Oct. 1"), ("2008-11-01", "Nov. 1"), ("2009-05-01", "May 2009")]:
    svg.append(f'<line class="edge gray" x1="{X(d):.1f}" y1="430" x2="{X(d):.1f}" y2="436" style="stroke-width:1"/>'
               f'<text class="ctr xs" x="{X(d):.1f}" y="450">{label}</text>')
svg.append('<text class="xs" x="4" y="466">Copper dots are runs and failures; teal dots are government responses.</text>')
svg.append("</svg></div>")
fence = "`" * 3   # raw-HTML fence for Quarto
print(f"\n{fence}{{=html}}\n" + "\n".join(svg) + f"\n{fence}\n")
```

::: {.fig-caption}
**Figure @@N@@. The 2007–09 crisis was a sequence of runs.** [The run on the shadow banking system]{.fig-sub} The crisis was a sequence of runs, each on a different kind of
short-term funding, and the government answered each one in turn. September and October 2008 are drawn about ten times
wider per day than the rest of the timeline. The spread is Moody's Baa corporate yield minus the 10-year Treasury
yield, daily. Sources: dates as in the text (Mishkin, Chapters 11-12; Federal Reserve, Treasury, and FDIC releases);
Federal Reserve Bank of St. Louis via FRED (BAA10Y).
:::
