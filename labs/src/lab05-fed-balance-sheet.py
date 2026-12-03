# %% [markdown]
# # Lab 5: The Fed's balance sheet
#
# **ACC 453, Money and Banking · Chapter 11 · in-class lab**
#
# Every Thursday the Fed publishes its balance sheet in the H.4.1 release. In this lab you
# chart what the Fed owns and what it owes, estimate what it pays in interest, and track the
# losses it has piled up since 2022. Do it after today's case. Plan on about 25 minutes.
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
# ## 1. What the Fed owns
#
# Each series below is a Wednesday level from the H.4.1, in **millions** of dollars. The
# cell converts them to trillions. "Everything else" is total assets minus the two kinds of
# bonds: loans, repos, foreign-currency swaps, and smaller items.

# %%
assets = pd.DataFrame({
    "Treasuries": fred("TREAST"),
    "Mortgage-backed securities": fred("WSHOMCB"),
    "Total assets": fred("WALCL"),
}) / 1_000_000                                            # millions → trillions
assets["Everything else"] = (assets["Total assets"] - assets["Treasuries"]
                             - assets["Mortgage-backed securities"])

start = "2007"        # change it and rerun

ax = assets.loc[start:, ["Treasuries", "Mortgage-backed securities", "Everything else"]].plot.area(
    figsize=(9, 4.5), linewidth=0)
ax.set_title("Federal Reserve assets")
ax.set_xlabel("")
ax.set_ylabel("Trillions of dollars")
plt.figtext(0.01, 0.01, "Source: Board of Governors H.4.1 via FRED (TREAST, WSHOMCB, WALCL).", fontsize=8)
plt.show()

# %% [markdown]
# Before 2008 the Fed's balance sheet was under \$1 trillion. The jumps are the crisis
# responses of 2008–14 and 2020–22; the declines are the Fed letting bonds mature without
# replacing them.
#
# ## 2. What the Fed owes
#
# The Fed pays for what it buys by creating reserves, so its liabilities grew with its
# assets. Currency (Federal Reserve notes) pays no interest. Reserves and overnight reverse
# repos (ON RRP) do.

# %%
liabilities = pd.DataFrame({
    "Currency": fred("WLFN"),
    "Reserves": fred("WRBWFRBL"),
    "Overnight reverse repos": fred("WLRRAOL"),
    "Treasury's account (TGA)": fred("WDTGAL"),
}) / 1_000_000

ax = liabilities.loc[start:].plot(figsize=(9, 4.5))
ax.set_title("Main Federal Reserve liabilities")
ax.set_xlabel("")
ax.set_ylabel("Trillions of dollars")
plt.figtext(0.01, 0.01, "Source: Board of Governors H.4.1 via FRED (WLFN, WRBWFRBL, WLRRAOL, WDTGAL).", fontsize=8)
plt.show()

# %% [markdown]
# ## 3. What the Fed pays in interest
#
# The Fed pays interest on reserves at the IORB rate (`IORB`, daily, percent). A rough
# estimate of its yearly interest bill is that rate times reserves plus ON RRP balances.
# ON RRP actually pays a little less than IORB, so the estimate runs slightly high. The
# cell lines up the daily rate with the weekly balance sheet by carrying each Wednesday's
# rate forward.

# %%
iorb = fred("IORB")
weekly = liabilities.loc["2022":].copy()
weekly["IORB"] = iorb.reindex(weekly.index, method="ffill")
weekly["Interest bill"] = (weekly["IORB"] / 100
                           * (weekly["Reserves"] + weekly["Overnight reverse repos"]) * 1000)  # billions a year

ax = weekly["Interest bill"].plot(figsize=(9, 4), color="black")
ax.set_title("Rough interest bill on reserves and ON RRP, at that week's rate")
ax.set_xlabel("")
ax.set_ylabel("Billions of dollars a year")
plt.figtext(0.01, 0.01, "Source: Board of Governors H.4.1 via FRED (WRBWFRBL, WLRRAOL, IORB); author's calculation.", fontsize=8)
plt.show()

# %% [markdown]
# On the other side, the Fed earns interest on its bonds, much of which it bought when rates
# were low. When its interest bill is larger than its interest income, it loses money.
#
# ## 4. The losses
#
# When the Fed loses money, it stops sending its profits to the Treasury and records a
# **deferred asset**: the earnings it must keep before remittances can resume (Chapter 11,
# Section 5). The H.4.1 reports it as a negative "earnings remittances due to the U.S.
# Treasury" (`RESPPLLOPNWW`, millions). The cell flips the sign so the deferred asset is a
# positive number.

# %%
deferred = -fred("RESPPLLOPNWW") / 1000                   # millions → billions, sign flipped

ax = deferred["2021":].plot(figsize=(9, 4), color="black")
ax.axhline(0, color="gray", linewidth=0.8)
ax.set_title("The Fed's deferred asset (accumulated losses not yet earned back)")
ax.set_xlabel("")
ax.set_ylabel("Billions of dollars")
plt.figtext(0.01, 0.01, "Source: Board of Governors H.4.1 via FRED (RESPPLLOPNWW).", fontsize=8)
plt.show()

# %% [markdown]
# ## Before you leave

# %%
latest = deferred.index[-1]

def change_over(weeks):
    return deferred.iloc[-1] - deferred.iloc[-1 - weeks]

print(f"Latest week: {latest:%B %d, %Y}")
print(f"Deferred asset (billions of dollars):  {deferred.iloc[-1]:,.1f}")
print(f"Change over the past 4 weeks:          {change_over(4):+,.1f}")
print(f"Change over the past 52 weeks:         {change_over(52):+,.1f}")
print(f"Peak: {deferred.max():,.1f}, week of {deferred.idxmax():%B %d, %Y}")

# %% [markdown]
# **Question.** Is the Fed's deferred asset growing or shrinking now? What does that tell
# you about whether the Federal Reserve System as a whole is currently earning more in
# interest than it pays? Answer in two sentences.
#
# **Your answer:**
