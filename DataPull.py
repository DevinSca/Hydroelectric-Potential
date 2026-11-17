"""DataPull.py — download and prepare non-powered dam data for our group project.

WHAT THIS SCRIPT DOES
1. Downloads ORNL's dataset of non-powered US dams (and caches it locally).
2. Loads the CSV and keeps the original data for comparison.
3. Renames key fields, converts head and flow to SI units, and marks usable rows.
4. Optionally fetches USGS daily river-flow data for a *specified* gage.
5. Saves cleaned CSV files for the group's separate energy-modeling scripts.

SETUP / RUN (from the project folder)
    python -m pip install pandas requests
    python DataPull.py
    python DataPull.py --show-columns
    python DataPull.py --refresh             # re-download the ORNL dataset

OUTPUTS
    data/TechPotentialNPDs.csv             original ORNL data (download cache)
    processed_data/dams_cleaned.csv        cleaned dam data for teammates
    processed_data/usgs_daily_flow.csv     only if --site was specified

HOW A TEAMMATE CAN USE THE RESULT
    import pandas as pd
    dams = pd.read_csv('processed_data/dams_cleaned.csv')
    ready = dams[dams['ready_for_power_model']]
    # ready['head_m'] and ready['flow_m3s'] are SI-unit model inputs.

IMPORTANT SCIENTIFIC LIMITATIONS
- ORNL annual/monthly head and flow are modeled inputs; they are not guaranteed
  to equal net turbine head or water legally/physically available to a turbine.
- A dam's flow and a USGS gage's flow must NOT be joined without verifying
  the gage location, diversions, tributaries, and operating conditions.
- This file prepares data only. Power/energy calculations belong elsewhere.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import pandas as pd
import requests

## Unit conversions used throughout the cleaned output.
FT_TO_M = 0.3048
CFS_TO_M3S = 0.028316846592
ORNL_CSV_URL = (
    "https://hydrosource.s3.us-east-2.amazonaws.com/files/data/datasets/"
    "hydropower-capacity-us-npd/TechPotentialNPDs.csv"
)

# Rename selected ORNL columns into simpler names used by the modeling team.
# These mappings were checked against the columns in our ORNL download.
# If ORNL changes its CSV, verify the field descriptions before editing.
COLUMN_MAP = {
    "nididfull": "dam_id",
    "lat": "latitude",
    "long": "longitude",
    "head_ft_yr": "head_ft",
    "q_cfs_yr": "flow_cfs",
}

# Reuse the same month names when converting all 12 monthly head/flow fields.
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")



def download_dam_data(csv_path: str | Path, refresh: bool = False) -> Path:
    """Download the official ORNL CSV once, or again with --refresh."""
    # Cached downloads make repeated runs fast and avoid unnecessary requests.
    path = Path(csv_path)
    if path.is_file() and not refresh:
        print(f"Using cached ORNL dataset: {path}")
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading ORNL dataset from {ORNL_CSV_URL}")
    try:
        response = requests.get(ORNL_CSV_URL, timeout=90)
        response.raise_for_status()
        # Avoid silently caching a webpage or access-denied message as CSV.
        first_line = response.content.split(b"\n", 1)[0]
        if b"," not in first_line or b"<html" in response.content[:300].lower():
            raise ValueError("ORNL response did not look like a CSV file")
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_bytes(response.content)
        temporary.replace(path)
    except (requests.RequestException, ValueError) as exc:
        raise RuntimeError(
            "Automatic ORNL download failed. Check your internet connection or "
            "visit https://hydrosource.ornl.gov/data/datasets/hydropower-capacity-us-npd/ "
            "to check whether the download location has changed."
        ) from exc
    print(f"Downloaded {path.stat().st_size:,} bytes to {path}")
    return path


def load_dam_data(csv_path: str | Path) -> pd.DataFrame:
    """Read the ORNL CSV; retain IDs as text and all original columns."""
    path = Path(csv_path)
    if not path.is_file():
        raise FileNotFoundError(f"Download the ORNL CSV and save it here: {path}")
    # Read everything as text first so IDs retain leading zeros. Numeric fields
    # are converted explicitly during cleaning; blanks become missing values.
    return pd.read_csv(path, dtype=str, low_memory=False).replace(r"^\s*$", pd.NA, regex=True)


def clean_dam_data(raw: pd.DataFrame, column_map: dict[str, str] | None = None) -> pd.DataFrame:
    """Rename verified fields, add safe conversions, and flag missing values.

    Does not delete dams for missing head or flow; these are valuable flags.
    Does not assume all ORNL output columns are physical input measurements.
    """
    # Work on a copy so the original raw dataframe stays unchanged.
    df = raw.copy()
    mapping = COLUMN_MAP if column_map is None else column_map
    unknown = set(mapping) - set(df.columns)
    if unknown:
        raise ValueError(f"Mapped source columns not found: {sorted(unknown)}")
    if len(set(mapping.values())) != len(mapping):
        raise ValueError("Each mapped destination column must be unique")
    df = df.rename(columns=mapping)
    # ORNL annual modeled head/flow, not necessarily net head/turbine-available flow.
    # Convert only known numerical fields; invalid entries become NaN (missing).
    numeric_columns = ["head_ft", "flow_cfs", "latitude", "longitude", "cap_mw", "gen_mwh_yr", "cf_yr", "q30_cfs"]
    numeric_columns += [f"head_ft_{m}" for m in MONTHS]
    numeric_columns += [f"q_cfs_{m}" for m in MONTHS]
    numeric_columns += [f"gen_mwh_{m}" for m in MONTHS]
    numeric_columns += [f"cf_{m}" for m in MONTHS]
    for name in numeric_columns:
        if name in df.columns:
            df[name] = pd.to_numeric(df[name].astype("string").str.replace(",", "", regex=False), errors="coerce")
    # Add SI-unit columns while preserving the original imperial-unit columns.
    # Missing/nonphysical head is excluded; zero flow is allowed (no generation).
    for suffix in ("", *(f"_{m}" for m in MONTHS)):
        head_src = f"head_ft{suffix}"
        flow_src = f"flow_cfs" if not suffix else f"q_cfs{suffix}"
        if head_src in df.columns:
            df[f"head_m{suffix}"] = (df[head_src] * FT_TO_M).where(df[head_src] > 0)
        if flow_src in df.columns:
            df[f"flow_m3s{suffix}"] = (df[flow_src] * CFS_TO_M3S).where(df[flow_src] >= 0)
    # Preserve original annual source fields and monthly source fields.
    # These flags tell teammates which rows have the two minimum inputs for
    # a simple P = rho*g*Q*H*efficiency model (not full site feasibility).
    df["has_head"] = df["head_m"].notna() if "head_m" in df else False
    df["has_flow"] = df["flow_m3s"].notna() if "flow_m3s" in df else False
    df["ready_for_power_model"] = df["has_head"] & df["has_flow"]
    return df


def get_usgs_daily_flow(site_id: str, start: str, end: str) -> pd.DataFrame:
    """Fetch USGS daily MEAN discharge (00060 / 00003) for a known gage.

    Site must be checked manually for its relation to the dam, diversions,
    tributaries, and releases. Values are observed river discharge, NOT
    necessarily turbine-available flow.
    """
    # This is optional: only used when --site is supplied on the command line.
    if not re.fullmatch(r"\d{8,15}", site_id):
        raise ValueError("USGS site ID must contain 8 to 15 digits (as text)")
    start_date, end_date = pd.Timestamp(start), pd.Timestamp(end)
    if start_date > end_date:
        raise ValueError("Start date must be before or equal to end date")
    url = "https://waterservices.usgs.gov/nwis/dv/"
    params = {
        "format": "json", "sites": site_id, "startDT": start_date.strftime("%Y-%m-%d"),
        "endDT": end_date.strftime("%Y-%m-%d"), "parameterCd": "00060", "statCd": "00003",
        "siteStatus": "all",
    }
    response = requests.get(url, params=params, timeout=45)
    response.raise_for_status()
    payload = response.json()
    records = []
    # USGS JSON can contain multiple time series. Keep only discharge (00060).
    for series in payload.get("value", {}).get("timeSeries", []):
        variable = series.get("variable", {})
        if not any(c.get("value") == "00060" for c in variable.get("variableCode", [])):
            continue
        for group in series.get("values", []):
            for item in group.get("value", []):
                records.append({"date": item.get("dateTime"), "flow_cfs": item.get("value"),
                                "qualifiers": ",".join(item.get("qualifiers", []))})
    result = pd.DataFrame(records, columns=["date", "flow_cfs", "qualifiers"])
    if result.empty:
        print(f"No daily discharge data returned for USGS site {site_id} in this date range")
        return result.assign(flow_m3s=pd.Series(dtype=float), usgs_site_id=pd.Series(dtype=str))
    result["date"] = pd.to_datetime(result["date"], utc=True).dt.strftime("%Y-%m-%d")
    result["flow_cfs"] = pd.to_numeric(result["flow_cfs"], errors="coerce")
    result.loc[result["flow_cfs"] < 0, "flow_cfs"] = float("nan")
    result["flow_m3s"] = result["flow_cfs"] * CFS_TO_M3S
    result["usgs_site_id"] = site_id
    return result.sort_values("date").drop_duplicates("date").reset_index(drop=True)


def export_data(dams: pd.DataFrame, output_dir: str | Path, flow: pd.DataFrame | None = None) -> None:
    """Save cleaned data without silently linking unrelated dam and gage rows."""
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    # The group should use this exported CSV rather than re-downloading data
    # in every calculation/plotting script.
    dams.to_csv(output / "dams_cleaned.csv", index=False)
    if flow is not None:
        flow.to_csv(output / "usgs_daily_flow.csv", index=False)
    print(f"Saved {len(dams):,} dam records to {output / 'dams_cleaned.csv'}")
    print(f"Ready for power modeling: {int(dams['ready_for_power_model'].sum()):,}")
    if flow is not None:
        print(f"Saved {len(flow):,} daily flow records to {output / 'usgs_daily_flow.csv'}")


def main() -> None:
    # Command-line options let us run the same script without editing code.
    parser = argparse.ArgumentParser(description="Clean ORNL NPD data and optionally fetch USGS flow")
    parser.add_argument("--csv", default="data/TechPotentialNPDs.csv", help="Local cache path for ORNL CSV")
    parser.add_argument("--refresh", action="store_true", help="Download a fresh copy even if cached")
    parser.add_argument("--output", default="processed_data")
    parser.add_argument("--show-columns", action="store_true")
    parser.add_argument("--site", help="Verified USGS gage ID (8-15 digits)")
    parser.add_argument("--start", default="2020-01-01")
    parser.add_argument("--end", default="2020-12-31")
    args = parser.parse_args()
    # Main pipeline: download -> load -> clean -> optional USGS -> export.
    download_dam_data(args.csv, refresh=args.refresh)
    raw = load_dam_data(args.csv)
    if args.show_columns:
        print("ORNL source columns:")
        for col in raw.columns:
            print(f"  {col}")
        return
    cleaned = clean_dam_data(raw)
    flow = get_usgs_daily_flow(args.site, args.start, args.end) if args.site else None
    export_data(cleaned, args.output, flow)



# Run main() only when executed directly, not when another file imports us.
if __name__ == "__main__":
    main()
