"""Download FDIC BankFind call-report data for the banks in series.yaml and cache it.

Like fetch_data.py, this exists so the book, slides, and games read cached CSVs and never
the live API. The BankFind API is public and needs no key.

    python site/data_scripts/fetch_bankfind.py          # everything below
    python site/data_scripts/fetch_bankfind.py banks    # just the named banks
    python site/data_scripts/fetch_bankfind.py bands    # just the size-band statistics
    python site/data_scripts/fetch_bankfind.py failures # FDIC failed-bank list (since 1934)
    python site/data_scripts/fetch_bankfind.py summary  # institution counts by year (since 1934)

Outputs (all under site/data/fdic/):
    banks/<cert>.csv        one row per quarter for each bank in series.yaml
    bands/<band>.csv        per-quarter median and mean of each ratio across every
                            insured commercial bank whose assets fall in the band
                            (our own computation, not the UBPR's peer statistics)
    bands/<band>_banks.csv  the bank-level rows behind those statistics, for
                            percentiles and for checking any one bank in the band
    failures.csv            every FDIC-insured failure and assistance transaction since
                            1934, one row each (banks and savings institutions; SAVR says
                            which insurance fund, so banks are SAVR in FDIC, BIF, or DIF)
    summary.csv             year-end counts of FDIC-insured institutions and their branches,
                            national totals: CB = commercial banks, SI = savings institutions
    _manifest.json          fetch date, fields, and row counts

Dollar amounts are in thousands, as BankFind reports them. Income-statement dollar
items (charge-offs, recoveries) are year-to-date; the BankFind ratios (NTLNLSR, ROA,
ROE) are already annualized.
"""

from __future__ import annotations

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests
import yaml

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE.parent / "data" / "fdic"

# Commercial-bank charter classes in BankFind (N = national, SM = state member,
# NM = state nonmember). Savings institutions (SB, SA) are left out of size bands.
COMMERCIAL = {"N", "SM", "NM"}


def api_get(base_url: str, endpoint: str, **params) -> list[dict]:
    """Return the rows of one BankFind request, retrying once on a network error."""
    params.setdefault("format", "json")
    for attempt in range(2):
        try:
            resp = requests.get(f"{base_url}/{endpoint}", params=params, timeout=60)
            resp.raise_for_status()
            return [row["data"] for row in resp.json()["data"]]
        except (requests.RequestException, KeyError, ValueError):
            if attempt:
                raise
            time.sleep(2)
    return []


def quarter_ends(start: str, end: str) -> list[str]:
    """Quarter-end dates from start to end inclusive, as YYYYMMDD strings."""
    return [d.strftime("%Y%m%d") for d in pd.date_range(start, end, freq="QE")]


def fetch_bank(cfg: dict, cert: int) -> pd.DataFrame:
    rows = api_get(
        cfg["base_url"], "financials",
        filters=f"CERT:{cert} AND REPDTE:[{cfg['start']} TO 99991231]",
        fields=",".join(["CERT", "REPDTE", "NAMEFULL", "STALP", "BKCLASS"] + cfg["fields"]),
        sort_by="REPDTE", sort_order="ASC", limit=10000,
    )
    df = pd.DataFrame(rows).drop(columns=["ID"], errors="ignore")
    df["REPDTE"] = pd.to_datetime(df["REPDTE"], format="%Y%m%d")
    return df


def fetch_band(cfg: dict, band: dict, dates: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Per-quarter median and mean of each ratio across one asset-size band, plus the
    bank-level panel they were computed from (so percentiles can be reproduced). Fields in
    band_fields are carried in the panel for derived ratios but get no median."""
    lo, hi = band["min_assets_thousands"], band["max_assets_thousands"]
    ratios = cfg["band_ratios"]
    out, panel = [], []
    for date in dates:
        rows = api_get(
            cfg["base_url"], "financials",
            filters=f"REPDTE:{date} AND ASSET:[{lo} TO {hi}]",
            fields=",".join(["CERT", "NAMEFULL", "STALP", "BKCLASS", "ASSET", "EQ"] + ratios
                             + cfg.get("band_fields", [])),
            limit=10000,
        )
        if not rows:
            continue  # quarter not yet published
        df = pd.DataFrame(rows)
        df = df[df["BKCLASS"].isin(COMMERCIAL)].drop(columns=["ID"], errors="ignore")
        df["EQA"] = 100 * pd.to_numeric(df["EQ"]) / pd.to_numeric(df["ASSET"])
        df.insert(0, "REPDTE", pd.to_datetime(date))
        panel.append(df)
        rec = {"REPDTE": pd.to_datetime(date), "n_banks": len(df)}
        for col in ratios + ["EQA"]:
            vals = pd.to_numeric(df[col], errors="coerce")
            rec[f"{col}_median"] = vals.median()
            rec[f"{col}_mean"] = vals.mean()
        out.append(rec)
        time.sleep(0.2)
    return pd.DataFrame(out), pd.concat(panel, ignore_index=True)


def fetch_failures(cfg: dict) -> pd.DataFrame:
    rows = api_get(
        cfg["base_url"], "failures",
        fields="CERT,NAME,PSTALP,CHCLASS1,FAILDATE,FAILYR,SAVR,RESTYPE,RESTYPE1,QBFASSET,QBFDEP",
        sort_by="FAILDATE", sort_order="ASC", limit=10000,
    )
    df = pd.DataFrame(rows).drop(columns=["ID"], errors="ignore")
    df["FAILDATE"] = pd.to_datetime(df["FAILDATE"], format="%m/%d/%Y")
    return df.sort_values("FAILDATE")


def fetch_summary(cfg: dict) -> pd.DataFrame:
    """Year-end institution counts from the BankFind summary (historical) endpoint. It
    reports one row per year, class, and state, plus aggregate rows ("U.S. States and DC",
    "U.S. Territories", "All States and Territories"); only the national row is kept, so
    summing over states would count every bank three times."""
    rows = api_get(
        cfg["base_url"], "summary",
        filters='STNAME:"All States and Territories"',
        fields="YEAR,CB_SI,BANKS,BRANCHES", limit=10000,
    )
    df = pd.DataFrame(rows).drop(columns=["ID"], errors="ignore")
    df["YEAR"] = pd.to_numeric(df["YEAR"])
    out = df.pivot_table(index="YEAR", columns="CB_SI", values=["BANKS", "BRANCHES"], aggfunc="sum")
    out.columns = [f"{cls}_{field.lower()}" for field, cls in out.columns]
    return out.reset_index().sort_values("YEAR")


def main(argv: list[str]) -> None:
    cfg = yaml.safe_load((HERE / "series.yaml").read_text(encoding="utf-8"))["fdic"]
    which = set(argv) or {"banks", "bands", "failures", "summary"}
    manifest_path = OUT_DIR / "_manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    fetched = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    if "banks" in which:
        (OUT_DIR / "banks").mkdir(parents=True, exist_ok=True)
        for cert, info in cfg["banks"].items():
            df = fetch_bank(cfg, cert)
            df.to_csv(OUT_DIR / "banks" / f"{cert}.csv", index=False)
            manifest[f"banks/{cert}"] = {
                "name": info["name"], "role": info["role"], "rows": len(df),
                "first": str(df["REPDTE"].min().date()), "last": str(df["REPDTE"].max().date()),
                "fetched": fetched,
            }
            print(f"{cert:>6}  {info['name']:<32} {len(df):>3} quarters")

    if "bands" in which:
        (OUT_DIR / "bands").mkdir(parents=True, exist_ok=True)
        today = datetime.now().strftime("%Y-%m-%d")
        dates = quarter_ends(cfg["start"], today)
        for key, band in cfg["size_bands"].items():
            df, banks = fetch_band(cfg, band, dates)
            df.to_csv(OUT_DIR / "bands" / f"{key}.csv", index=False)
            banks.to_csv(OUT_DIR / "bands" / f"{key}_banks.csv", index=False)
            manifest[f"bands/{key}"] = {
                "desc": band["desc"], "rows": len(df), "ratios": cfg["band_ratios"],
                "last": str(df["REPDTE"].max().date()), "fetched": fetched,
            }
            print(f"{key:<12} {len(df):>3} quarters, latest n = {df['n_banks'].iloc[-1]}")

    if "failures" in which:
        df = fetch_failures(cfg)
        df.to_csv(OUT_DIR / "failures.csv", index=False)
        manifest["failures"] = {
            "desc": "FDIC failures and assistance transactions (banks and thrifts)",
            "rows": len(df), "first": str(df["FAILDATE"].min().date()),
            "last": str(df["FAILDATE"].max().date()), "fetched": fetched,
        }
        print(f"failures     {len(df):>4} rows, {df['FAILDATE'].min().year}-{df['FAILDATE'].max().year}")

    if "summary" in which:
        df = fetch_summary(cfg)
        df.to_csv(OUT_DIR / "summary.csv", index=False)
        manifest["summary"] = {
            "desc": "Year-end counts of FDIC-insured institutions (CB = commercial banks, "
                    "SI = savings institutions) and branches, national row of /summary",
            "rows": len(df), "first": int(df["YEAR"].min()), "last": int(df["YEAR"].max()),
            "fetched": fetched,
        }
        print(f"summary      {len(df):>4} years, {df['YEAR'].min()}-{df['YEAR'].max()}")

    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
