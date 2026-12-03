# %% [markdown]
# # Lab 2: Inflation and growth rates
#
# **ACC 453, Money and Banking · Chapters 2 and 3 · in-class lab**
#
# A price index measures the level of prices; inflation is how fast that level changes. In
# this lab you turn price indexes into inflation rates three ways, compare them with the
# Fed's 2 percent target, and do the same for real GDP. It follows video 00.3 and Appendix A,
# Section 6. Plan on about 25 minutes.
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
# ## 1. A level is not a rate
#
# Pull the CPI (`CPIAUCSL`) and look for missing months before you transform it.
# `.asfreq("MS")` gives the series one row for every month (`MS` means month start), left
# blank if FRED has no value for that month. The second line lists the blanks.

# %%
cpi = fred("CPIAUCSL").asfreq("MS")
cpi[cpi.isna()]

# %% [markdown]
# FRED has no CPI value for October 2025. That matters for the next step.
#
# To get twelve-month inflation, compare each month with the same month a year earlier.
# `pct_change(12)` compares each row with the row twelve places up, which is the same month
# a year earlier only because `.asfreq` made sure no month is skipped. `fill_method=None`
# keeps a missing price missing instead of copying the month before it.

# %%
cpi_inflation = 100 * cpi.pct_change(12, fill_method=None)
cpi_inflation.tail(14).round(2)

# %% [markdown]
# The blank in October 2025 carries into October 2026: a year with a missing endpoint has
# no twelve-month change. That gap is honest. Filling it in would invent a price.
#
# ## 2. The measure the Fed targets
#
# The Fed's 2 percent target is for PCE inflation (`PCEPI`), not CPI. Core PCE
# (`PCEPILFE`) leaves out food and energy, whose prices swing more. The chart shades
# recessions using NBER dates (`USREC` is 1 in a recession month).

# %%
pce = fred("PCEPI").asfreq("MS")
core = fred("PCEPILFE").asfreq("MS")
pce_inflation = 100 * pce.pct_change(12, fill_method=None)
core_inflation = 100 * core.pct_change(12, fill_method=None)
recession = fred("USREC")

start = "2000"        # change it and rerun

ax = pce_inflation[start:].plot(figsize=(9, 4), color="black", label="PCE")
core_inflation[start:].plot(ax=ax, color="tab:blue", label="Core PCE")
ax.axhline(2, linestyle="--", color="gray", label="2% target")
r = recession[start:]
ax.fill_between(r.index, 0, 1, where=r == 1, color="lightgray",
                transform=ax.get_xaxis_transform())
ax.set_title("PCE inflation, percent change from a year earlier")
ax.set_xlabel("")
ax.set_ylabel("Percent")
ax.legend()
plt.figtext(0.01, 0.01, "Source: BEA via FRED (PCEPI, PCEPILFE); NBER recessions (USREC).", fontsize=8)
plt.show()

# %% [markdown]
# ## 3. A faster read: annualized changes
#
# Twelve-month inflation answers "how much did prices rise over the past year?" It moves
# slowly, because eleven of its twelve months are old news. To see where inflation is
# heading, compare the latest three months and annualize: compound the three-month rate
# over four three-month periods.

# %%
core_3m = 100 * ((core / core.shift(3)) ** 4 - 1)

recent = pd.DataFrame({
    "12-month": core_inflation,
    "3-month, annualized": core_3m,
})
recent.tail(12).round(2)

# %% [markdown]
# A three-month rate is noisier, because one unusual month carries a third of its weight.
# Neither measure is wrong; they answer different questions. If the three-month rate sits
# below the twelve-month rate for several months, the twelve-month rate is likely to fall.
#
# ## 4. The same tools on GDP
#
# Real GDP (`GDPC1`) is quarterly, so a year is four rows. News reports quote the
# annualized quarterly rate, which compounds one quarter's growth over four quarters
# (Chapter 3, Section 3).

# %%
gdp = fred("GDPC1").asfreq("QS")                       # QS: quarter start
growth = pd.DataFrame({
    "From a year earlier": 100 * gdp.pct_change(4, fill_method=None),
    "Quarter, annualized": 100 * ((1 + gdp.pct_change(1, fill_method=None)) ** 4 - 1),
})
growth.tail(8).round(1)

# %% [markdown]
# ## 5. Money growth and inflation
#
# Today's case compares two times the money supply surged, 2008–14 and 2020–22. The chart
# below puts M2 growth and CPI inflation on one axis. Change `start` to see a longer view.

# %%
m2 = fred("M2SL").asfreq("MS")
m2_growth = 100 * m2.pct_change(12, fill_method=None)

start = "2006"

ax = m2_growth[start:].plot(figsize=(9, 4), color="tab:green", label="M2 growth")
cpi_inflation[start:].plot(ax=ax, color="black", label="CPI inflation")
ax.axhline(0, color="gray", linewidth=0.8)
ax.set_title("M2 growth and CPI inflation, percent change from a year earlier")
ax.set_xlabel("")
ax.set_ylabel("Percent")
ax.legend()
plt.figtext(0.01, 0.01, "Source: Board of Governors and BLS via FRED (M2SL, CPIAUCSL).", fontsize=8)
plt.show()

# %% [markdown]
# ## Before you leave

# %%
latest = core.dropna().index[-1]
print(f"Latest month: {latest:%B %Y}")
print(f"PCE inflation, 12-month:        {pce_inflation[latest]:.1f}%")
print(f"Core PCE inflation, 12-month:   {core_inflation[latest]:.1f}%")
print(f"Core PCE, 3-month annualized:   {core_3m[latest]:.1f}%")

# %% [markdown]
# **Question.** Using these numbers, is inflation above or below the Fed's 2 percent target,
# and is it moving toward the target or away from it? Say which number tells you each.
#
# **Your answer:**
