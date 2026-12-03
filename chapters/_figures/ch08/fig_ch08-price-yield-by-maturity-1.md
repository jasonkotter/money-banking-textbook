```{python}
import numpy as np

def price(y, years, coupon=0.04, face=100):
    """Price of a semi-annual coupon bond at annual yield y."""
    n, c, r = 2 * years, coupon / 2 * face, y / 2
    t = np.arange(1, n + 1)
    return (c / (1 + r) ** t).sum() + face / (1 + r) ** n

ys = np.linspace(0.01, 0.08, 141)
fig = go.Figure()
for years, color, width in [(2, LIGHT, 2), (10, GRAY, 2), (30, TEAL, 3)]:
    p = [price(y, years) for y in ys]
    fig.add_scatter(x=ys * 100, y=p, name=f"{years}-year", line=dict(color=color, width=width),
                    hovertemplate=f"{years}-year at %{{x:.2f}}%: %{{y:.2f}}<extra></extra>")
    fig.add_annotation(x=8, y=p[-1], text=f"{years}-year", showarrow=False, xanchor="left", xshift=4,
                       font=dict(size=13, color=INK))
# duration line for the 30-year bond at 4%: slope = -modified duration × price
h = 1e-4
slope = (price(0.04 + h, 30) - price(0.04 - h, 30)) / (2 * h) / 100   # price change per percentage point
x = np.array([2.5, 6.5])
fig.add_scatter(x=x, y=100 + slope * (x - 4), name="30-year duration line", mode="lines",
                line=dict(color=COPPER, width=2, dash="dash"), hoverinfo="skip")
fig.add_annotation(x=5, y=price(0.05, 30), text=f"At 5%: {price(0.05, 30):.2f} actual / {100 + slope:.1f} duration",
                   ax=110, ay=-90, arrowcolor=GRAY, bgcolor="rgba(255,255,255,0.9)", font=dict(size=12, color=INK))
house_style(fig, 460)
fig.update_layout(hovermode="closest", showlegend=False, margin=dict(t=20, r=70))
fig.update_xaxes(title="Yield to maturity", ticksuffix="%", range=[1, 8])
fig.update_yaxes(title="Price (per 100 of face value)")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. The longer the maturity, the more a bond's price falls when yields rise.** [Price and yield for bonds of three maturities]{.fig-sub} Every bond's price falls as its yield rises, and
the longer the maturity, the steeper and more curved the fall. All three bonds pay a 4% coupon semi-annually; the
dashed line is the 30-year bond's duration approximation at 4%. Illustrative; computed from the bond pricing
formula.
:::
