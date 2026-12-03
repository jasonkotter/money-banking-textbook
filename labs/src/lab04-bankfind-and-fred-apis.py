# %% [markdown]
# # Lab 4: Bank data from the BankFind and FRED APIs
#
# **ACC 453, Money and Banking · Chapter 7 · goes with video 07.6 and the in-class lab**
#
# This notebook pulls quarterly data for one bank and a group of peer banks from the FDIC's
# BankFind API, takes the peer median of each ratio, and charts the bank against its peers.
# Part 2 calls the FRED API with your own key. It follows Appendix B, Section 4 and
# Appendix A, Section 7.
#
# **Before you start:** use **File → Save a copy in Drive** and work in your copy. Then use
# **Runtime → Run all** to see what the notebook produces before you change anything.
#
# An API is a web address that sends back data instead of a web page. The BankFind API needs
# no key or account.

# %%
import requests                     # talks to the web API
import pandas as pd                 # turns the data into a table
import matplotlib.pyplot as plt     # draws the charts

# %% [markdown]
# # Part 1: A bank and its peers
#
# ## The inputs
#
# These are the only lines you need to change. Every bank has an FDIC certificate number;
# look it up on [BankFind](https://banks.data.fdic.gov/bankfind-suite/bankfind) if you
# don't know it. Put each peer's number in quotes and separate them with commas. There is no
# magic number of peers.

# %%
FOCAL_BANK_CERT = "2270"            # Zions Bancorporation, N.A.

PEER_BANK_CERTS = [
    "17281",                        # City National Bank
    "32541",                        # Flagstar Bank
    "4977",                         # First Horizon Bank
    "57512",                        # Western Alliance Bank
    "31628",                        # East West Bank
]

NUM_QUARTERS = 8                    # how many recent quarters to pull

# Bank of Utah and the five peers from Chapter 7's worked example. To use them, delete the
# "# " at the start of the next two lines and run this cell again.
# FOCAL_BANK_CERT = "17159"         # Bank of Utah
# PEER_BANK_CERTS = ["17964", "22134", "20164", "11666", "18059"]

# %% [markdown]
# ## The fields
#
# The API returns only the fields you ask for. To find a field's name, download a page of
# ratios from BankFind (its CSV has a column of API names) or search the
# [BankFind glossary](https://banks.data.fdic.gov/docs/) with **View by topic**. Check the
# glossary's definition to make sure a field measures what you think it does.

# %%
API_FIELDS = [
    "NIMY",                         # net interest margin, percent
    "ROA",                          # return on assets, percent
    "ROE",                          # return on equity, percent
    "CHBAL",                        # cash and balances due from banks, $ thousands
    "SCUST",                        # U.S. Treasury securities, $ thousands
    "ASSET",                        # total assets, $ thousands
]

# %% [markdown]
# ## Getting one bank's data
#
# The function below sends one request for one bank: which bank, which fields, and how many
# quarters, newest first. If the FDIC sends back an error instead of data, the function stops
# and says which bank failed. The address is `api.fdic.gov/banks`; older code
# that uses `banks.data.fdic.gov/api` points to the FDIC's previous address.
#
# The last step builds a ratio the FDIC does not report: cash plus Treasuries as a percent
# of assets, a simple measure of liquidity. Because all three pieces are in thousands of
# dollars, the units cancel.

# %%
def get_bank_data(cert_number):
    """Download recent quarterly data for one bank, indexed by report date."""
    url = "https://api.fdic.gov/banks/financials"
    params = {
        "filters": f"CERT:{cert_number}",              # one bank
        "fields": ",".join(["REPDTE"] + API_FIELDS),   # the columns we want
        "sort_by": "REPDTE",                           # by report date...
        "sort_order": "DESC",                          # ...newest first
        "limit": NUM_QUARTERS,
    }
    response = requests.get(url, params=params)
    if response.status_code != 200:
        raise Exception(f"Request failed for CERT {cert_number}: HTTP {response.status_code}")

    rows = [item["data"] for item in response.json()["data"]]
    if not rows:
        raise Exception(f"No data for CERT {cert_number}. Check the certificate number.")

    df = pd.DataFrame(rows)
    df["REPDTE"] = pd.to_datetime(df["REPDTE"], format="%Y%m%d")
    df = df.set_index("REPDTE").sort_index()

    # Our own ratio: (cash + Treasuries) / total assets, in percent
    df["liquid_assets_to_assets"] = 100 * (df["CHBAL"] + df["SCUST"]) / df["ASSET"]
    return df

# %% [markdown]
# ## Pulling every bank, and the peer median
#
# `METRICS` lists the measures to compare. Cash, Treasuries, and assets were only needed to
# build the liquidity ratio, so they are left out. For each quarter, the peer median is the
# middle peer's value. A median suits a peer comparison because one unusual bank cannot drag
# it around the way it drags an average; `.mean()` in place of `.median()` would also work.

# %%
focal_df = get_bank_data(FOCAL_BANK_CERT)
peer_dfs = {cert: get_bank_data(cert) for cert in PEER_BANK_CERTS}

METRICS = ["ROE", "ROA", "NIMY", "liquid_assets_to_assets"]

peers = pd.concat(peer_dfs, names=["CERT"])                  # every peer in one table
median_df = peers[METRICS].groupby(level="REPDTE").median()  # median across peers, each quarter
median_df = median_df.reindex(focal_df.index)                # keep the focal bank's quarters

combined = focal_df[METRICS].add_prefix("focal_").join(median_df.add_prefix("peer_median_"))
combined.to_csv("bank_comparison_data.csv")
combined.round(2)

# %% [markdown]
# The table is also saved as `bank_comparison_data.csv` in the **Files** panel (the folder
# icon on the left). Colab deletes those files when the session ends, so download the ones
# you want to keep.
#
# ## The charts
#
# Each line of `charts` makes one chart: the metric, the title, the vertical-axis label, and
# the file name. To add a chart, add a line with the same four parts.

# %%
def plot_and_save(metric, title, y_label, filename):
    fig, ax = plt.subplots(figsize=(9, 5))
    quarters = focal_df.index.to_period("Q").astype(str)      # "2026Q3" rather than a date
    ax.plot(quarters, focal_df[metric], marker="o",
            label=f"Focal bank (CERT {FOCAL_BANK_CERT})")
    ax.plot(quarters, median_df[metric], marker="o", linestyle="--",
            label="Peer median")
    ax.set_title(title)
    ax.set_ylabel(y_label)
    ax.legend()
    ax.grid(True)
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(filename, dpi=150)
    plt.show()

charts = [
    ("ROE", "Bank Profitability: Return on Equity", "Percent", "chart_roe.png"),
    ("ROA", "Bank Profitability: Return on Assets", "Percent", "chart_roa.png"),
    ("liquid_assets_to_assets", "Liquidity: Cash + Treasuries to Assets", "Percent", "chart_liquidity.png"),
    ("NIMY", "Net Interest Margin", "Percent", "chart_nim.png"),
]

for metric, title, y_label, filename in charts:
    plot_and_save(metric, title, y_label, filename)

# %% [markdown]
# ## Your turn
#
# 1. **Swap in Bank of Utah.** In the inputs cell, uncomment the two Bank of Utah lines,
#    then use **Runtime → Run all**. Is Bank of Utah's ROE above or below its peer median?
# 2. **Add a field.** The efficiency ratio's API name is `EEFFR` (it is not the effective
#    federal funds rate). Add it to `API_FIELDS` and `METRICS`, add a line to `charts`, and
#    run everything again. A higher efficiency ratio means the bank spends more to earn each
#    dollar of revenue.
#
# # Part 2: The FRED API
#
# FRED has an API too. It works the same way, except that it needs a free key.
#
# 1. Request a key on the [FRED API key page](https://fred.stlouisfed.org/docs/api/api_key.html)
#    (you need a free FRED account).
# 2. In Colab, open the **Secrets** panel (the key icon on the left), add a secret named
#    `FRED_API_KEY`, paste your key as its value, and turn on **Notebook access**.
#
# Secrets keeps the key out of the notebook, so you can share the notebook without sharing
# the key. Don't print the key or a request URL that contains it.

# %%
from google.colab import userdata

FRED_API_KEY = userdata.get("FRED_API_KEY")

def fred_api(endpoint, **params):
    """Call one FRED API endpoint and return its JSON reply as a dictionary."""
    url = "https://api.stlouisfed.org/fred/" + endpoint
    params.update(api_key=FRED_API_KEY, file_type="json")
    response = requests.get(url, params=params)
    if response.status_code != 200:
        raise Exception(f"FRED request failed: HTTP {response.status_code}")
    return response.json()

# %% [markdown]
# Unlike the CSV link from the earlier labs, the API also returns a series' description.
# The `series` endpoint gives its title, units, and last update; `series/observations`
# gives the data. Here is the charge-off rate on all loans at commercial banks, from
# Chapter 7.

# %%
info = fred_api("series", series_id="CORALACBS")["seriess"][0]
print(info["title"])
print("Units:", info["units"], "|", info["frequency"], "|", info["seasonal_adjustment"])
print("Last updated:", info["last_updated"])

obs = fred_api("series/observations", series_id="CORALACBS")["observations"]
chargeoffs = pd.DataFrame(obs)[["date", "value"]]
chargeoffs["date"] = pd.to_datetime(chargeoffs["date"])
chargeoffs["value"] = pd.to_numeric(chargeoffs["value"], errors="coerce")
chargeoffs = chargeoffs.set_index("date")["value"]

ax = chargeoffs.plot(figsize=(9, 4), color="black")
ax.set_title("Net charge-off rate, all loans, all commercial banks")
ax.set_xlabel("")
ax.set_ylabel("Percent, annualized")
plt.figtext(0.01, 0.01, "Source: Board of Governors via FRED API (CORALACBS).", fontsize=8)
plt.show()

# %% [markdown]
# `errors="coerce"` turns any value FRED reports as missing (a period, `.`) into a blank
# rather than an error. The rate is already annualized and net of recoveries, so don't
# annualize it again. Packages such as `fredapi` wrap these requests in one line each; writing
# the request yourself shows exactly what you are asking FRED for.
#
# ## Before you leave
#
# Run Part 1 for Bank of Utah and the worked example's peers (Your turn, step 1), then run
# the cell below.

# %%
q = focal_df.index[-1]
print(f"Latest quarter: {q:%B %d, %Y}  (focal bank CERT {FOCAL_BANK_CERT})")
print(f"Focal bank ROE: {focal_df.loc[q, 'ROE']:.1f}%   Peer median ROE: {median_df.loc[q, 'ROE']:.1f}%")
last = chargeoffs.dropna().index[-1]
print(f"Charge-off rate, all commercial banks, {last.year} Q{last.quarter}: {chargeoffs[last]:.2f}%")

# %% [markdown]
# **Question.** In the latest quarter, is Bank of Utah's ROE above or below its peer median,
# and by how much? Is the charge-off rate for all banks today high or low compared with its
# history in the chart above? Answer in two sentences.
#
# **Your answer:**
