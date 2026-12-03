```{python}
# Commercial banks: Weber's state-bank failures to 1860, Census suspensions 1864-1933,
# FDIC failures and assistance transactions after
hist = pd.read_csv(HISTORY / "bank_failures_long_run.csv").set_index("year")
years = range(1800, 2026)
early = hist["commercial_failures"].where(hist.index < 1934).reindex(years)
failed = hist["failures"].reindex(years)
assisted = hist["assistance"].reindex(years)

# Savings institutions, kept separate: mutual savings banks to 1933 (Census X 745),
# then every FDIC-list institution that is not a commercial bank (savings banks, S&Ls)
susp = pd.read_csv(EXTERNAL / "hsus1975" / "x741_745_suspensions_1864_1933.csv").set_index("year")
fails = pd.read_csv(FDIC / "failures.csv")
fails = fails[(fails["FAILYR"] <= 2025) & ~fails["CHCLASS1"].isin(["N", "SM", "NM"])]
savings = pd.concat([susp["mutual_savings_x745"],
                     fails.groupby("FAILYR").size().reindex(range(1934, 2026), fill_value=0)]).reindex(years)

series = [("Failures to 1860, suspensions 1864–1933", early, "#0E6268"),
          ("Commercial bank failures", failed, TEAL),
          ("Commercial bank assistance transactions", assisted, "#7FB8BA"),
          ("Savings institutions", savings, LIGHT)]
fig = go.Figure()
for name, s, color in series:
    fig.add_bar(x=list(years), y=s, name=name, marker_color=color,
                hovertemplate="%{x}: %{y:,}<extra>" + name + "</extra>")
banks = hist["commercial_failures"].reindex(years)
stack = sum(s.fillna(0) for _, s, _ in series)
for x, txt, ax, ay in [(1819, f"1819: {banks[1819]:.0f}", 0, -40),
                       (1841, f"1837–43: {banks.loc[1837:1843].sum():.0f}", 0, -60),
                       (1893, f"Panic of 1893: {banks[1893]:,.0f}", 0, -40),
                       (1933, f"1930–33: {banks.loc[1930:1933].sum():,.0f}", -70, 0),
                       (1937, f"1937: {banks[1937]:.0f}", 25, -60),
                       (1988, f"1980–94: {banks.loc[1980:1994].sum():,.0f}; peak {banks[1988]:.0f} in 1988", 0, -60),
                       (2010, f"2008–13: {banks.loc[2008:2013].sum():.0f}", 0, -40)]:
    fig.add_annotation(x=x, y=stack[x], text=txt, ax=ax, ay=ay, arrowcolor=GRAY, font=dict(size=12, color=INK))
fig.add_vline(x=1933.5, line=dict(color=GRAY, dash="dot", width=1))
fig.add_annotation(x=1934, y=0.55, yref="paper", text="FDIC begins", showarrow=False, xanchor="left",
                   font=dict(size=11, color=GRAY))
house_style(fig, 480)
fig.update_layout(barmode="stack", bargap=0.1, hovermode="x unified", margin=dict(t=70))
fig.update_yaxes(title="Number per year")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Bank failures came in waves until deposit insurance.** [U.S. bank failures, since 1800]{.fig-sub} Banks failed in waves for more than a century, after the panics of
1819, 1837, 1857, and 1893 and worst of all in the early 1930s; after deposit insurance arrived in 1934, failures
stayed rare for four decades, until the savings-and-loan and 2008 crises. Bars count commercial banks. Through 1860
they are state banks that failed (Weber's estimates of each bank's last day in business); 1861-1863 have no data;
from 1864 to 1933 they are suspensions of national, state, and private banks, which include banks that later
reopened (years ended June 30 through 1891); from 1934 they are FDIC-insured commercial banks that failed or received
assistance. Savings institutions (mutual savings banks before 1934; savings banks and savings and loans after) are in
light gray. Source: Warren E. Weber, listing of U.S. state banks, 1782-1860 (Federal Reserve Bank of Minneapolis
research database; methods in *Journal of Economic History* 66, 2006); U.S. Bureau of the Census, *Historical
Statistics of the United States, Colonial Times to 1970*, series X 741-745; FDIC, BankFind Suite failures and
assistance transactions, accessed 2026-10-19. Built from `site/data/history/bank_failures_long_run.csv`.
:::
