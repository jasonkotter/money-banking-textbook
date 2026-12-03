# %% [markdown]
# # Lab 1: Pulling money data from FRED
#
# **ACC 453, Money and Banking · Chapter 2 · in-class lab**
#
# In this lab you pull data straight from FRED into Python, chart the money supply, and
# check a number from Chapter 2 against today's data. It follows video 00.2 and Appendix A,
# Section 5. Plan on about 25 minutes.
#
# **Before you start:** use **File → Save a copy in Drive** and work in your copy. Run the
# cells in order with **Shift+Enter**. The last cell asks one question about today's data;
# answer it before you leave.

# %%
import pandas as pd
import matplotlib.pyplot as plt

# %% [markdown]
# ## 1. One series, one line
#
# Every FRED series has an ID, shown in parentheses after its title on the series page.
# M2 is `M2SL`. FRED's graph link returns any series as a CSV file, and pandas can read that
# link directly. No account or key is needed.

# %%
url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=M2SL"
m2 = pd.read_csv(url, index_col=0, parse_dates=True)
m2.tail()

# %% [markdown]
# `index_col=0` makes the dates the row labels, and `parse_dates=True` reads them as dates.
# `tail()` shows the last five rows, so you can see the latest month FRED has.
#
# The CSV carries dates and numbers but not units. Open the
# [M2SL series page](https://fred.stlouisfed.org/series/M2SL) and check them before you
# use the numbers: M2 is in **billions of dollars**, **monthly**, **seasonally adjusted**.
#
# ## 2. A function, so you never type the link again

# %%
def fred(series_id):
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=" + series_id
    return pd.read_csv(url, index_col=0, parse_dates=True)[series_id]

m2 = fred("M2SL")
m1 = fred("M1SL")

# %% [markdown]
# `fred("M2SL")` now returns M2 as a single column (pandas calls it a Series), with the
# dates attached. Any FRED ID works.
#
# ## 3. M1 and M2
#
# The next cell plots both since 2000, converted from billions to trillions. Change
# `"2000"` to another year and rerun it to see a longer or shorter history.

# %%
start = "2000"

ax = (m2[start:] / 1000).plot(figsize=(9, 4), label="M2", color="black")
(m1[start:] / 1000).plot(ax=ax, label="M1", color="tab:blue")
ax.set_title("M1 and M2")
ax.set_xlabel("")
ax.set_ylabel("Trillions of dollars")
ax.legend()
plt.figtext(0.01, 0.01, "Source: Board of Governors via FRED (M1SL, M2SL).", fontsize=8)
plt.show()

# %% [markdown]
# M1 more than triples in a single month in 2020. The next cell shows the months around the jump.

# %%
(m1["2020-03":"2020-06"] / 1000).round(1)

# %% [markdown]
# Did the amount of money people could spend more than triple between April and May 2020?
# Chapter 2, Section 2 explains the jump: in May 2020 the Fed began counting savings
# deposits in M1. M2 already included them, which is why M2 has no jump. When a series
# moves this much in one observation, check for a change in definition before you look for
# an economic story.
#
# ## 4. Velocity
#
# The quantity theory, $MV = PY$, needs velocity: how many times a year the average dollar
# of M2 is spent on final goods and services. FRED reports it as `M2V`, quarterly.

# %%
velocity = fred("M2V")

ax = velocity.plot(figsize=(9, 4), color="black")
ax.set_title("Velocity of M2")
ax.set_xlabel("")
ax.set_ylabel("Ratio of nominal GDP to M2")
plt.figtext(0.01, 0.01, "Source: St. Louis Fed via FRED (M2V).", fontsize=8)
plt.show()

# %% [markdown]
# The quantity theory predicts that more money raises prices if velocity holds steady.
# Velocity has not held steady for long. Note what it did in 2020, when M2 grew fastest.
#
# ## Before you leave
#
# The cell below measures how much M2 and consumer prices (`CPIAUCSL`) have grown since
# February 2020, the month before the pandemic hit.

# %%
cpi = fred("CPIAUCSL")

def growth_since(series, date):
    """Percent change from the observation on `date` to the latest one."""
    return 100 * (series.iloc[-1] / series[date] - 1)

print(f"M2, latest ({m2.index[-1]:%B %Y}): ${m2.iloc[-1] / 1000:.1f} trillion")
print(f"M2 growth since February 2020:  {growth_since(m2, '2020-02-01'):.0f}%")
print(f"CPI growth since February 2020: {growth_since(cpi, '2020-02-01'):.0f}%")

# %% [markdown]
# Money grew more than prices. (The CPI stands in for $P$ here; the theory's $P$ is the
# price level of everything in GDP, but the two moved similarly.) In $MV = PY$, two other
# pieces have to make up the difference: velocity ($V$) and real GDP ($Y$, FRED ID `GDPC1`). Both are quarterly, so
# compare with the first quarter of 2020. Edit the two lines below to measure them, then
# run the cell.

# %%
# Your turn: fill in the IDs, then run.
# print(f"Velocity growth since 2020 Q1:     {growth_since(fred('____'), '2020-01-01'):.0f}%")
# print(f"Real GDP growth since 2020 Q1:     {growth_since(fred('____'), '2020-01-01'):.0f}%")

# %% [markdown]
# **Question.** Using today's numbers, how did the difference between money growth and
# price growth since early 2020 split between velocity and real output? Answer in one or
# two sentences.
#
# **Your answer:**
