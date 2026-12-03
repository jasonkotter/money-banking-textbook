"""Download past vintages of a few FRED series from ALFRED and cache them as CSVs.

ALFRED is FRED's archive of earlier releases: each observation comes with the real-time
period (realtime_start to realtime_end) during which that value was the published one.
Figures that show revisions read these files, never the live API.

    python site/data_scripts/fetch_vintages.py           # every window in WINDOWS
    python site/data_scripts/fetch_vintages.py PAYEMS    # just this series' windows

Needs the FRED_API_KEY used by fetch_data.py (no-key fallback: none; ALFRED needs the API).
Writes site/data/alfred/<SERIES>_<obs_start>_<obs_end>.csv (date, realtime_start,
realtime_end, value) and site/data/alfred/_manifest.json (fetch time and window per file).
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_data import FredError, fred_api, get_api_key  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "data" / "alfred"

# (series, first observation, last observation, earliest vintage, used by)
WINDOWS = [
    ("PAYEMS", "2022-12-01", "2023-01-01", "2023-02-01", "fig:ch03-payroll-revisions-1 (January 2023 gain)"),
    ("PAYEMS", "2025-12-01", "2026-01-01", "2026-02-01", "fig:ch03-payroll-revisions-1 (January 2026 gain)"),
    ("GDPC1", "2025-07-01", "2025-10-01", "2026-01-01", "fig:ch03-payroll-revisions-1 (2025 Q4 GDP table)"),
]


def fetch(series_id: str, obs_start: str, obs_end: str, rt_start: str, key: str) -> pd.DataFrame:
    """Every published value of the observations in [obs_start, obs_end], vintage by vintage."""
    data = fred_api("series/observations", key, series_id=series_id,
                    observation_start=obs_start, observation_end=obs_end,
                    realtime_start=rt_start, realtime_end="9999-12-31")
    df = pd.DataFrame(data["observations"])[["date", "realtime_start", "realtime_end", "value"]]
    df["value"] = pd.to_numeric(df["value"], errors="coerce")   # "." marks a missing value
    return df.sort_values(["date", "realtime_start"]).reset_index(drop=True)


def main(wanted: list[str]) -> None:
    key = get_api_key()
    if not key:
        sys.exit("FRED_API_KEY not set; ALFRED vintages need the API.")
    OUT.mkdir(parents=True, exist_ok=True)
    manifest_path = OUT / "_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    for sid, a, b, rt, used in WINDOWS:
        if wanted and sid not in wanted:
            continue
        try:
            df = fetch(sid, a, b, rt, key)
        except FredError as exc:
            print(f"{sid} {a}..{b}: {exc}")
            continue
        name = f"{sid}_{a}_{b}.csv"
        df.to_csv(OUT / name, index=False)
        manifest[name] = {"series": sid, "observations": [a, b], "vintages_from": rt,
                          "rows": len(df), "latest_vintage": df["realtime_start"].max(),
                          "fetched_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
                          "used_by": used}
        print(f"{name:40s} {len(df):3d} rows, latest vintage {df['realtime_start'].max()}")
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
