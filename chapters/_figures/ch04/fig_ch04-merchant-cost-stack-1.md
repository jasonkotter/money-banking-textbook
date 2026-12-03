```{python}
import numpy as np
size = np.geomspace(1, 200, 300)                       # purchase size in dollars
credit = np.full_like(size, 2.25)                      # typical credit interchange, percent
debit = (0.22 + 0.0005 * size) / size * 100            # Regulation II cap: 21¢ + 0.05% + 1¢ fraud adjustment
cash = np.zeros_like(size)
fig = go.Figure()
fig.add_scatter(x=size, y=debit, name="Debit (regulated)", line=dict(color=COPPER, width=2.5),
                hovertemplate="&#36;%{x:.2f} purchase: %{y:.2f}%<extra>Debit</extra>")
fig.add_scatter(x=size, y=credit, name="Credit", line=dict(color=TEAL, width=2.5),
                hovertemplate="&#36;%{x:.2f} purchase: %{y:.2f}%<extra>Credit</extra>")
fig.add_scatter(x=size, y=cash, name="Cash", line=dict(color=GRAY, width=2.5),
                hovertemplate="&#36;%{x:.2f} purchase: about 0%<extra>Cash</extra>")
fig.add_annotation(x=np.log10(10), y=2.25, text="Crossover near &#36;10", ax=50, ay=-50,
                   arrowcolor=GRAY, font=dict(size=13, color=INK))
house_style(fig, 420)
fig.update_layout(hovermode="closest", margin=dict(t=50))
fig.update_xaxes(type="log", title="Purchase size (log scale)", tickvals=[1, 2, 5, 10, 20, 50, 100, 200], tickprefix="$")
fig.update_yaxes(title="Cost to the merchant (% of purchase)", ticksuffix="%", range=[-0.5, 12])
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Credit cards cost merchants the most, except on small purchases.** [What each payment method costs a merchant]{.fig-sub} For most purchases credit cards cost merchants
the most to accept, but debit's fixed fee makes it the costlier card below about &#36;10. Illustrative;
actual fees vary by network, card, and merchant. Debit uses the Regulation II cap for large issuers
(21 cents plus 0.05 percent plus a 1-cent fraud adjustment); credit uses a typical 2.25 percent.
:::
