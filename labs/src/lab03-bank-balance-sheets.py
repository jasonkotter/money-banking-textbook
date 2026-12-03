# %% [markdown]
# # Lab 3: The banking system's balance sheet
#
# **ACC 453, Money and Banking · Chapter 5 · in-class lab**
#
# Chapter 5 says a bank loan creates a deposit. The Fed's weekly H.8 release adds up the
# balance sheets of every commercial bank in the country, so it lets you watch loans and
# deposits move together. In this lab you combine several series into one table, put them
# in the same units, and measure what happened after March 2020 and since. Do it after
# today's case. Plan on about 25 minutes.
#
# **Before you start:** use **File → Save a copy in Drive** and work in your copy. Run the
# cells in order. The last cell asks one question about today's data; answer it before you
# leave.

# %%
import pandas as pd
import matplotlib.pyplot as plt

def fred(series_id):
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=" + series_id
    return pd.read_csv(url, index_col=0, parse_dates=True)[series_id]

# %% [markdown]
# ## 1. Three series, two releases, two units
#
# | FRED ID | What it is | Release | Units |
# |---|---|---|---|
# | `TOTCI` | Commercial and industrial (C&I) loans, all commercial banks | H.8 | billions of dollars |
# | `TOTLL` | All loans and leases, all commercial banks | H.8 | billions of dollars |
# | `DPSACBW027SBOG` | Deposits, all commercial banks | H.8 | billions of dollars |
# | `WSHOSHO` | Securities the Fed holds outright | H.4.1 | **millions** of dollars |
#
# All four are weekly, dated on Wednesdays, and the H.8 series are seasonally adjusted.
# The Fed's holdings come from a different release, in different units. Adding millions to
# billions gives a number that is wrong by a factor of a thousand, so convert first.

# %%
banks = pd.DataFrame({
    "C&I loans": fred("TOTCI"),
    "All loans": fred("TOTLL"),
    "Deposits": fred("DPSACBW027SBOG"),
    "Fed securities": fred("WSHOSHO") / 1000,       # millions → billions
})
banks = banks.dropna()                               # keep weeks that all four report
banks.tail().round(0)

# %% [markdown]
# `pd.DataFrame` lines the four series up by date, so each row is one Wednesday. When you
# combine series, pandas matches them by their date labels, not by their position. That is
# why every series must be on the same calendar; a monthly series next to these weekly ones
# would leave most rows blank.
#
# ## 2. The spring of 2020
#
# The next cell measures the change in each series between two Wednesdays: March 11, 2020,
# the week before firms rushed to draw their credit lines, and April 1. Change the dates to
# measure any other window.

# %%
before, after = "2020-03-11", "2020-04-01"

change = banks.loc[after] - banks.loc[before]
change.round(0)

# %% [markdown]
# Each draw on a credit line created a deposit at the moment of the draw. Deposits rose
# even more than C&I loans did, though, so loans were not the only source of new deposits in
# those three weeks. The Fed was also buying bonds, and a Fed purchase from a nonbank
# creates a deposit too (Chapter 5, Section 5).
#
# ## 3. The longer view
#
# The chart shows each series' change since March 11, 2020, in trillions of dollars.

# %%
since = (banks.loc[before:] - banks.loc[before]) / 1000

ax = since.plot(figsize=(9, 4.5))
ax.axhline(0, color="gray", linewidth=0.8)
ax.set_title("Change since March 11, 2020")
ax.set_xlabel("")
ax.set_ylabel("Trillions of dollars")
plt.figtext(0.01, 0.01, "Source: Board of Governors H.8 and H.4.1 via FRED "
            "(TOTCI, TOTLL, DPSACBW027SBOG, WSHOSHO).", fontsize=8)
plt.show()

# %% [markdown]
# The chart has two phases. Through 2021, loans barely grew, while deposits rose by more
# than \$4 trillion, almost exactly in step with the Fed's bond holdings. From 2022 the Fed
# let its holdings shrink, and deposits fell with them for a while. Since 2023, deposits
# have grown again, this time alongside bank loans. Each pattern is consistent with one
# source of new deposits dominating, though a chart of totals cannot prove it, since many
# things move deposits at once.
#
# ## 4. Your turn: a ratio
#
# Banks' loan-to-deposit ratio is all loans divided by deposits. Both are in billions, so
# the units cancel. Uncomment the lines below (delete the `# ` at the start of each), run
# the cell, and look at what happened to the ratio after 2020.

# %%
# loans_to_deposits = 100 * banks["All loans"] / banks["Deposits"]
# ax = loans_to_deposits.plot(figsize=(9, 4), color="black")
# ax.set_title("Loans as a percent of deposits, all commercial banks")
# ax.set_xlabel("")
# ax.set_ylabel("Percent")
# plt.show()

# %% [markdown]
# ## Before you leave

# %%
latest = banks.index[-1]
growth = banks.loc[latest] - banks.loc[before]
print(f"Latest week: {latest:%B %d, %Y}")
print(f"Change since March 11, 2020 (billions of dollars):")
print(growth.round(0).to_string())

# %% [markdown]
# **Question.** Since March 11, 2020, how much have deposits grown, compared with all loans
# and the Fed's bond holdings? Chapter 5 says that both a bank loan and a Fed purchase from
# a nonbank create deposits. Using these numbers and the chart in Part 3, which source looks
# larger in 2020–21, and which since 2023? Answer in two or three sentences.
#
# **Your answer:**
