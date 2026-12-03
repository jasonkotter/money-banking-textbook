"""Build long-run series of U.S. commercial bank counts and failures, 1783 to today.

Splices three verified sources on one basis, commercial banks: national, state, and
private commercial banks, without mutual savings banks or thrifts, in both series.

    Counts    1783-1861  Weber (2006), JEH Table 2, banks excluding branches, 1 January
              1862-1863  gap: no source on this basis (Census counts banks plus branches here)
              1864-1872  Census X 580, all banks, June 30 (probably excludes savings banks)
              1873-1874  gap: Census includes savings banks here but cannot separate them
              1875-1933  Census X 580 minus X 687 (savings banks), June 30
              1934-      FDIC BankFind summary, commercial banks, December 31
    Failures  1783-1860  Weber's bank listing (Minneapolis Fed dataset): banks whose disposition
                         is "failed", by year of the estimated end date; branch entries excluded
              1861-1863  gap: Weber ends 1 January 1861; Census begins with the year to June 1864
              1864-1933  Census X 741 minus X 745 (suspensions excluding mutual savings banks)
              1934-      FDIC failures list, commercial charters (N, SM, NM), failures plus
                         assistance transactions, by year of failure

Inputs are the cached files under site/data/ (see site/data/external/README.md for the
sources and transcriptions); run fetch_bankfind.py summary failures first to refresh the FDIC
pieces. Reading Weber's .xlsx needs openpyxl (in site/environment.yml).

    python site/data_scripts/build_bank_history.py

Outputs (site/data/history/):
    bank_counts_long_run.csv     year, commercial_banks, as_of, source, note, plus the
                                 Census all-bank and savings-bank counts behind 1864-1933
    bank_failures_long_run.csv   year, commercial_failures, failures, assistance,
                                 closed (Weber years: banks that closed without failing),
                                 period, source, note, banks_at_start, banks_at_start_as_of,
                                 failure_rate_pct (commercial_failures / banks_at_start * 100)
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
EXT = DATA / "external"
OUT_DIR = DATA / "history"

COMMERCIAL = {"N", "SM", "NM"}  # FDIC charter classes for commercial banks
LAST_FULL_YEAR = 2025  # FDIC summary is year-end; the current year is incomplete


def read(path: Path, index: str = "year") -> pd.DataFrame:
    return pd.read_csv(path).set_index(index)


def weber_listing() -> pd.DataFrame:
    """Weber's listing of state banks, 1782-1860, one row per bank, without branch entries.

    Table 2 counts banks and branches separately, but the listing also carries 89 branch
    offices (Iowa, Indiana, Ohio, and a few others) named "..., Branch"; they are dropped so
    the listing matches Table 2's banks column (within 8 banks a year except 1855, where the
    listing has 48 more, probably from revisions after the article). The workbook's last rows
    are a footnote and a "counts" total, not banks; only rows with a two-letter state are kept.
    """
    df = pd.read_excel(EXT / "weber2006" / "banks_fixed.xlsx")
    df = df[df["State"].astype(str).str.fullmatch(r"[A-Z]{2}")]
    df = df[~df["Bank"].str.contains("branch", case=False)].copy()
    for col in ("begin", "end"):
        df[col] = pd.to_datetime(df[f"{col} date"], format="%m/%d/%Y", errors="coerce")
    return df


def build_counts() -> pd.DataFrame:
    weber = read(EXT / "weber2006" / "weber2006_table2.csv")
    x580 = read(EXT / "hsus1975" / "x580_number_of_banks_1834_1970.csv")
    x687 = read(EXT / "hsus1975" / "x687_savings_banks_1875_1940.csv")
    fdic = read(DATA / "fdic" / "summary.csv", index="YEAR")

    rows = []
    for year, n in weber["weber_banks"].items():
        rows.append(dict(year=year, commercial_banks=n, as_of="Jan 1",
                         source="Weber (2006) Table 2",
                         note="state banks in business, excluding branches"))
    for year in (1862, 1863):
        rows.append(dict(year=year, commercial_banks=None, as_of="", source="",
                         note="gap: Census counts for 1834-1863 include branches"))
    for year in range(1864, 1934):
        all_banks = x580.loc[year, "all_banks_x580"]
        if year < 1873:
            rows.append(dict(year=year, commercial_banks=all_banks, as_of="Jun 30",
                             source="Census X 580", all_banks_census=all_banks,
                             note="all reporting banks; built from state bank condition reports, "
                                  "so savings banks probably excluded (not verified)"))
            continue
        if year < 1875:
            rows.append(dict(year=year, commercial_banks=None, as_of="Jun 30",
                             source="Census X 580", all_banks_census=all_banks,
                             note="gap: nonnational counts estimated and include savings banks, "
                                  "which Census reports separately only from 1875"))
            continue
        savings = x687.loc[year, "savings_banks_x687"]
        notes = []
        if year < 1896:
            notes.append("savings banks include stock savings banks; Census calls pre-1896 counts incomplete")
        if year == 1896:
            notes.append("coverage break: on the earlier basis 9,469 all banks less 988 savings banks = 8,481")
        if x580.loc[year, "note"] == x580.loc[year, "note"]:  # not NaN
            notes.append(str(x580.loc[year, "note"]).split(";")[0])
        rows.append(dict(year=year, commercial_banks=all_banks - savings, as_of="Jun 30",
                         source="Census X 580 - X 687", all_banks_census=all_banks,
                         savings_banks_census=savings, note="; ".join(notes)))
    for year in range(1934, LAST_FULL_YEAR + 1):
        rows.append(dict(year=year, commercial_banks=fdic.loc[year, "CB_banks"], as_of="Dec 31",
                         source="FDIC BankFind summary",
                         note="insured and noninsured commercial banks (CB)"))

    df = pd.DataFrame(rows)
    df["commercial_banks"] = df["commercial_banks"].astype("Int64")
    for col in ("all_banks_census", "savings_banks_census"):
        df[col] = df[col].astype("Int64")
    return df[["year", "commercial_banks", "as_of", "source", "note",
               "all_banks_census", "savings_banks_census"]]


def build_failures() -> pd.DataFrame:
    susp = read(EXT / "hsus1975" / "x741_745_suspensions_1864_1933.csv")
    fail = pd.read_csv(DATA / "fdic" / "failures.csv")

    rows = []
    banks = weber_listing().dropna(subset=["end"])   # 14 banks have no dates
    end_year = banks["end"].dt.year
    for year in range(1783, 1861):
        rows.append(dict(year=year, commercial_failures=int(((banks["failed"] == 1) & (end_year == year)).sum()),
                         closed=int(((banks["closed"] == 1) & (end_year == year)).sum()),
                         period="calendar year (estimated end date)", source="Weber bank listing",
                         note="state banks (branch offices excluded) with disposition 'failed'"))
    for year in (1861, 1862, 1863):
        rows.append(dict(year=year, commercial_failures=None, period="", source="",
                         note="gap: Weber ends 1 January 1861; Census begins with the year to June 1864"))
    for year, r in susp.iterrows():
        n = int(r["total_x741"] - r["mutual_savings_x745"])
        period = "fiscal year ending Jun 30" if year < 1892 else "calendar year"
        note = "suspensions (some banks later reopened)"
        if 1892 <= year <= 1920:
            note += "; private banks on varying reporting years"
        if year == 1933:
            note += "; includes banks not licensed to reopen after the March holiday"
        rows.append(dict(year=year, commercial_failures=n, period=period,
                         source="Census X 741 - X 745", note=note))

    cb = fail[fail["CHCLASS1"].isin(COMMERCIAL)]
    by_type = cb.groupby(["FAILYR", "RESTYPE"]).size().unstack(fill_value=0)
    by_type = by_type.reindex(range(1934, LAST_FULL_YEAR + 1), fill_value=0)
    for year, r in by_type.iterrows():
        rows.append(dict(year=year, commercial_failures=int(r.sum()),
                         failures=int(r.get("FAILURE", 0)), assistance=int(r.get("ASSISTANCE", 0)),
                         period="calendar year", source="FDIC failures list",
                         note="FDIC-insured commercial banks; failures plus assistance transactions"))

    df = pd.DataFrame(rows)
    for col in ("commercial_failures", "failures", "assistance", "closed"):
        df[col] = df[col].astype("Int64")
    return df[["year", "commercial_failures", "failures", "assistance", "closed",
               "period", "source", "note"]]


def add_failure_rate(failures: pd.DataFrame, counts: pd.DataFrame) -> pd.DataFrame:
    """Divide each year's failures by the commercial banks in business when the year began.

    The denominator is the latest count dated at or before the start of the failure period:
    Weber's 1 January count for the same year (1783-1860); the previous year's June 30 Census
    count (1864-1933, whose failure years run to June 30 through 1891 and are calendar years
    after); the previous year's December 31 FDIC count (from 1935). 1934 uses June 1933, the
    last count before it. Years whose denominator falls in a gap (1864, 1874-1875) are left blank.
    """
    c = counts.set_index("year")
    out = failures.copy()
    start, as_of = [], []
    for year in out["year"]:
        if year <= 1860:
            ref, when = year, "Jan 1"
        else:
            ref, when = year - 1, c["as_of"].get(year - 1, "")
        n = c["commercial_banks"].get(ref)
        start.append(n)
        as_of.append(f"{when} {ref}" if pd.notna(n) else "")
    out["banks_at_start"] = pd.array(start, dtype="Int64")
    out["banks_at_start_as_of"] = as_of
    out["failure_rate_pct"] = (out["commercial_failures"] / out["banks_at_start"] * 100).astype("Float64").round(3)
    return out


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    counts = build_counts()
    failures = add_failure_rate(build_failures(), counts)
    counts.to_csv(OUT_DIR / "bank_counts_long_run.csv", index=False)
    failures.to_csv(OUT_DIR / "bank_failures_long_run.csv", index=False)

    c = counts.set_index("year")["commercial_banks"]
    f = failures.set_index("year")["commercial_failures"]
    print(f"counts   {counts['year'].min()}-{counts['year'].max()}, {c.notna().sum()} years; "
          f"splices: 1861 {c[1861]} -> 1864 {c[1864]}; 1933 {c[1933]} -> 1934 {c[1934]}")
    print(f"failures {failures['year'].min()}-{failures['year'].max()}; "
          f"1837-1843 {f.loc[1837:1843].sum()}, 1857-1858 {f.loc[1857:1858].sum()}, "
          f"1930-1933 {f.loc[1930:1933].sum()}, 1934-1940 {f.loc[1934:1940].sum()} "
          f"(Census X 741, all classes incl. noninsured, 1934-1940: 448)")
    r = failures.set_index("year")["failure_rate_pct"]
    print("highest failure rates (%):", r.nlargest(6).to_dict())


if __name__ == "__main__":
    main()
