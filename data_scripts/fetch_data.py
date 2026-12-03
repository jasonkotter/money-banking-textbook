"""Download every FRED series in series.yaml and cache it as a CSV.

The book, slides, and games read these cached files, never the live API, so a build
never breaks because a data source is down. Run this (or let the scheduled GitHub
Action run it) to refresh the data.

    python site/data_scripts/fetch_data.py            # all series
    python site/data_scripts/fetch_data.py GDP UNRATE  # just these

Uses the official FRED API, which needs a free key in the FRED_API_KEY environment
variable (GitHub Actions: a repository secret). The API also returns each series'
metadata (title, units, frequency, seasonal adjustment, last updated), saved to
_manifest.json so charts can label themselves. Without a key, the script falls back
to FRED's no-key CSV download and saves data only.
"""

from __future__ import annotations

import io
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests
import yaml

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE.parent / "data" / "fred"
FRED_API = "https://api.stlouisfed.org/fred"
FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"
METADATA_FIELDS = ["title", "units", "frequency", "seasonal_adjustment", "last_updated", "notes"]


class FredError(Exception):
    """A FRED request failed. The message never includes the API key."""


def get_api_key() -> str | None:
    """Return FRED_API_KEY from the environment.

    On Windows, a variable saved with [Environment]::SetEnvironmentVariable(..., "User")
    only reaches programs started afterward, so also check the saved user settings.
    """
    key = os.environ.get("FRED_API_KEY")
    if not key and sys.platform == "win32":
        import winreg

        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as handle:
                key = winreg.QueryValueEx(handle, "FRED_API_KEY")[0]
        except OSError:
            key = None
    return key.strip() if key else None


def fred_api(endpoint: str, api_key: str, **params) -> dict:
    """Call a FRED API endpoint and return the parsed JSON."""
    params.update(api_key=api_key, file_type="json")
    try:
        response = requests.get(f"{FRED_API}/{endpoint}", params=params, timeout=60)
    except requests.RequestException as exc:
        # requests errors can echo the full URL, which contains the key.
        raise FredError(f"{endpoint}: network error ({type(exc).__name__})") from None
    if response.status_code != 200:
        try:
            detail = response.json().get("error_message", "")
        except ValueError:
            detail = ""
        raise FredError(f"{endpoint}: HTTP {response.status_code} {detail}".strip())
    return response.json()


def fetch_with_api(series_id: str, api_key: str) -> tuple[pd.DataFrame, dict]:
    """Return (date, value) observations and metadata for one series via the API."""
    info = fred_api("series", api_key, series_id=series_id)["seriess"][0]
    metadata = {field: info.get(field) for field in METADATA_FIELDS}
    observations = fred_api("series/observations", api_key, series_id=series_id)["observations"]
    df = pd.DataFrame(observations)[["date", "value"]]
    df["value"] = pd.to_numeric(df["value"], errors="coerce")  # FRED marks missing values "."
    df.columns = ["date", series_id]
    df["date"] = pd.to_datetime(df["date"])
    return df.dropna(), metadata


def fetch_with_csv(series_id: str) -> tuple[pd.DataFrame, dict]:
    """Return (date, value) observations via the no-key CSV download (no metadata)."""
    response = requests.get(FRED_CSV.format(series_id=series_id), timeout=60)
    response.raise_for_status()
    df = pd.read_csv(io.StringIO(response.text), na_values=["."])
    df.columns = ["date", series_id]
    df["date"] = pd.to_datetime(df["date"])
    return df.dropna(), {}


def main(requested: list[str]) -> None:
    registry = yaml.safe_load((HERE / "series.yaml").read_text(encoding="utf-8"))
    series_ids = requested or list(registry["fred"])
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    api_key = get_api_key()
    if api_key:
        print("Using the FRED API (key found).")
    else:
        print("FRED_API_KEY not set: using the no-key CSV download; metadata will be skipped.")

    manifest_path = OUT_DIR / "_manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    failures = []

    for series_id in series_ids:
        try:
            if api_key:
                df, metadata = fetch_with_api(series_id, api_key)
            else:
                df, metadata = fetch_with_csv(series_id)
        except Exception as exc:  # keep going; report at the end
            failures.append(f"{series_id}: {exc}")
            continue
        df.to_csv(OUT_DIR / f"{series_id}.csv", index=False)
        entry = manifest.get(series_id, {})
        entry.update(metadata)
        entry.update(
            fetched_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
            source="fred-api" if api_key else "fred-csv",
            first=df["date"].min().strftime("%Y-%m-%d"),
            last=df["date"].max().strftime("%Y-%m-%d"),
            rows=len(df),
        )
        manifest[series_id] = entry
        print(f"{series_id:20s} {entry['first']} .. {entry['last']}  {entry.get('units', '')}")
        time.sleep(1.0)  # two requests per series; stays well under FRED's 120/minute limit

    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True))
    if failures:
        print("\nFailed:\n  " + "\n  ".join(failures))
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
