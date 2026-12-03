# %% [markdown]
# # Warm-up: Colab in five minutes
#
# **ACC 453, Money and Banking · Chapter 1 · ungraded**
#
# This notebook goes with video 00.1. It has no data download and nothing to hand in; its
# only job is to get you comfortable running Python in Colab before the first lab.
#
# **First, save your own copy.** Use **File → Save a copy in Drive** and work in the copy
# that opens. The original stays as I wrote it, so if anything goes wrong you can always
# start over from the book.
#
# A notebook has two kinds of cells. Text cells, like this one, explain what is going on.
# Code cells have a gray background and a play button. To run a code cell, click it and
# press **Shift+Enter**. Run the cells in order, from the top.

# %%
# Python tools for tables (pandas) and charts (matplotlib).
# Every lab starts with a cell like this one. Run it first.
import pandas as pd
import matplotlib.pyplot as plt

# %% [markdown]
# ## The data
#
# The next cell types in world GDP per person, in 2011 dollars, from the Maddison Project
# Database. It is the same data behind the growth figure in Chapter 1. The estimates for the
# 1800s are sparse, so the early years are decades apart. In the labs that follow, the data
# come straight from FRED instead of being typed in.

# %%
world_gdp_per_person = pd.Series({
    1820: 1_128, 1850: 1_301, 1870: 1_543, 1900: 2_265, 1920: 2_493, 1940: 3_413,
    1950: 3_360, 1960: 4_404, 1970: 5_971, 1980: 7_239, 1990: 8_211, 2000: 9_904,
    2010: 13_122, 2015: 14_713, 2016: 15_029, 2017: 15_416, 2018: 15_815,
    2019: 16_091, 2020: 15_461, 2021: 16_283, 2022: 16_677,
})
world_gdp_per_person.tail()

# %% [markdown]
# ## The chart
#
# The first line of the next cell sets the first year on the chart. Change `1820` to another
# year, such as 1900, 1950, or the year you were born, and run the cell again. Nothing you
# type here can break anything; the worst that can happen is an error message.

# %%
start = 1820          # the first year on the chart: change it and run the cell again

ax = world_gdp_per_person.loc[start:].plot(figsize=(9, 4), marker="o", color="black")
ax.set_title(f"World GDP per person since {start}")
ax.set_xlabel("")
ax.set_ylabel("2011 dollars")
plt.figtext(0.01, 0.01, "Source: Maddison Project Database, version 2023.", fontsize=8)
plt.show()

# %% [markdown]
# ## When something breaks
#
# If a cell shows a block of red text, read its **last line** first. That is where Python
# says what it could not do. `NameError: name 'strat' is not defined`, for example, means a
# name is misspelled or the cell that creates it has not run yet. If the notebook gets
# stuck, use **Runtime → Restart session**, then run the cells again from the top.
#
# ## One number
#
# Chapter 1 argues that sustained growth is recent and enormous. The cell below measures it.

# %%
base = 1820           # compare 2022 with this year (one listed above): try 1950

times = world_gdp_per_person[2022] / world_gdp_per_person[base]
print(f"The average person in the world produced {times:.1f} times as much in 2022 as in {base}.")

# %% [markdown]
# Change `base` in the cell above to `1950` and run it again. More of the growth since 1820
# happened after 1950 than before it, even though 1950 to 2022 is less than half the span.
