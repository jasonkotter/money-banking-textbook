```{python}
svb = bank(24735)                                     # Silicon Valley Bank, thousands of dollars
loss = (svb["SCHA"] - svb["SCHF"]) / 1e6              # HTM amortized cost minus fair value, billions
equity = svb["EQ"] / 1e6
y10 = fred("DGS10").dropna().loc["2019-12-31":"2022-12-31"]
fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.1, row_heights=[0.4, 0.6],
                    subplot_titles=("(a) 10-year Treasury yield",
                                    "(b) SVB: HTM unrealized loss vs. equity, billions"))
fig.add_scatter(x=y10.index, y=y10, name="10-year Treasury yield", line=dict(color=GRAY, width=1.5),
                hovertemplate="%{y:.2f}%", row=1, col=1)
fig.add_vline(x=pd.Timestamp("2022-03-16").timestamp() * 1000, line=dict(color=INK, width=1, dash="dot"))
fig.add_annotation(x="2022-03-16", y=y10.max(), text="Fed starts raising rates, March 2022", showarrow=False,
                   xanchor="right", xshift=-4, font=dict(size=12, color=INK), row=1, col=1)
fig.add_bar(x=loss.index, y=loss, name="HTM unrealized loss", width=40 * 86400000,
            marker_color=[COPPER if d >= pd.Timestamp("2022-09-30") else TEAL for d in loss.index],
            hovertemplate="%{x|%b %Y}: &#36;%{y:.1f}B<extra>HTM loss</extra>", row=2, col=1)
fig.add_scatter(x=equity.index, y=equity, name="Equity", mode="lines+markers", line=dict(color=INK, width=2),
                hovertemplate="%{x|%b %Y}: &#36;%{y:.1f}B<extra>Equity</extra>", row=2, col=1)
q3 = pd.Timestamp("2022-09-30")
fig.add_annotation(x=q3, y=loss[q3], text=f"Sept 2022: loss &#36;{loss[q3]:.1f}B > equity &#36;{equity[q3]:.1f}B",
                   ax=-160, ay=20, arrowcolor=GRAY, bgcolor="rgba(255,255,255,0.9)", font=dict(size=12, color=INK), row=2, col=1)
house_style(fig, 600)
fig.update_layout(margin=dict(t=40, b=40), legend=dict(y=-0.06, yanchor="top"), hovermode="closest")
fig.update_yaxes(ticksuffix="%", row=1, col=1)
fig.update_yaxes(tickprefix="$", row=2, col=1)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. By September 2022, SVB's hidden losses exceeded its equity.** [Silicon Valley Bank's unrealized losses]{.fig-sub} By September 2022 the unrealized loss on SVB's
held-to-maturity bonds, before taxes, was larger than its entire equity. Losses before taxes; a gain plots below zero. Source: FDIC
BankFind call reports, cert 24735, fields SCHA, SCHF, EQ; Board of Governors via FRED, DGS10; accessed 2026-10-19.
:::
