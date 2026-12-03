```{python}
loans = fred("TOTLL")                                   # loans and leases, all commercial banks (H.8)
cats = [("RELACBW027SBOG", "Real estate", TEAL, 2.75),  # backed by property
        ("CARACBW027SBOG", "Auto", INDIGO, 1.75),        # backed by the car
        ("CCLACBW027SBOG", "Credit cards", COPPER, 1.75)]  # no collateral
fig = go.Figure()
for sid, name, color, width in cats:
    share = (fred(sid) / loans * 100).dropna()
    fig.add_scatter(x=share.index, y=share, name=f"{name} {share.iloc[-1]:.1f}%",
                    line=dict(color=color, width=width), hovertemplate="%{y:.1f}%")
recession_bands(fig, "1973-01-01")
# FAS 166/167: securitized loans, mostly credit cards, moved onto bank balance sheets (H.8 notes,
# March 31, 2010). Levels are not adjusted, so the shares step at that week.
fig.add_vline(x="2010-03-31", line=dict(color=GRAY, width=1, dash="dot"))
fig.add_annotation(x="2010-03-31", y=66, text="accounting change,<br>Mar. 2010", showarrow=False,
                   xanchor="left", xshift=4, font=dict(size=11, color=GRAY), align="left")
house_style(fig, 470)
fig.update_yaxes(ticksuffix="%", range=[0, 70], title="Share of loans and leases")
fig.update_xaxes(range=["1973-01-01", loans.index[-1] + pd.DateOffset(months=6)])
label_lines(fig)
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Real estate, backed by the property, is the largest category of bank lending.** [Loan categories as a share of all loans and leases]{.fig-sub} Auto loans are backed by the car; credit card balances have no collateral. These are loan categories, not a measure of all secured lending: business loans may also be secured, and none of the lines shows covenants or credit scoring. The step in March 2010 is an accounting change that brought securitized loans, mostly credit card balances, back onto bank balance sheets. All U.S. commercial banks, seasonally adjusted, weekly; line labels give the latest week. Shaded bands are recessions. Source: Board of Governors H.8 via FRED (RELACBW027SBOG, CARACBW027SBOG, CCLACBW027SBOG, TOTLL, USREC).
:::
