import pandas as pd
import numpy as np
import requests

def get_dams():
    """
    Download USACE CWMS location records using API pagination.

    Returns
    -------
    pandas.DataFrame
        Original location data, including dam IDs, elevations,
        outflow measurements, measurement dates, and units.
    """

    url = (
        "https://geospatial.sec.usace.army.mil/server/rest/"
        "services/CWMS/cwms_all/FeatureServer/0/query"
    )

    columns = [
        "OBJECTID", "NIDID", "PUBLIC_NAME", "LOCATION_KIND_ID",
        "CUR_ELEV", "TW_ELEV", "CUR_OUTFLOW",
        "UNIT_ID_ELEV", "UNIT_ID_FLOW",
        "ELEV_DATE", "TW_ELEV_DATE", "OUTFLOW_DATE"
    ]

    # Whole bunch of stuff to make sure the JSON stops having errors
    records = []
    offset = 0
    page_size = 1000

    while True:
        params = {
            "where": "1=1",
            "outFields": ",".join(columns),
            "returnGeometry": "false",
            "orderByFields": "OBJECTID ASC",
            "resultOffset": offset,
            "resultRecordCount": page_size,
            "f": "json"
        }

        # Actually getting the data from the URL and vonverting to a JSON
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        # More stuff to stop errors
        if "error" in data:
            raise RuntimeError(data["error"])

        features = data.get("features", [])

        if not features:
            break

        for feature in features:
            records.append(feature["attributes"])

        offset += len(features)

        if len(features) < page_size:
            break

    return pd.DataFrame(records, columns=columns)



def clean_dams(dams):
    """
    Remove entire records missing a dam ID, upstream
    elevation, tailwater elevation, or current outflow.

    Parameters
    ----------
    dams : pandas.DataFrame
        Original CWMS dataset.

    Returns
    -------
    pandas.DataFrame
        Complete records with original row associations.
    """

    dams = dams.copy()

    required = [
        "NIDID", "CUR_ELEV", "TW_ELEV", "CUR_OUTFLOW"
    ]

    # Convert measurements to numbers; invalid entries become NaN
    for column in required[1:]:
        dams[column] = pd.to_numeric(
            dams[column], errors="coerce"
        )

    # Remove infinite measurement values
    dams[required[1:]] = dams[required[1:]].replace(
        [np.inf, -np.inf], np.nan
    )

    # Remove rows with missing measurements or identifiers
    dams = dams.dropna(subset=required).copy()

    # Standardize dam identifiers
    dams["NIDID"] = dams["NIDID"].astype(str).str.strip()

    # Remove blank identifiers
    dams = dams[dams["NIDID"] != ""]

    return dams.reset_index(drop=True)

def convert_dates(dams):
    """
    Convert Unix timestamps (milliseconds) into readable dates.

    Parameters
    ----------
    dams : pandas.DataFrame
        Cleaned dam dataset containing timestamp columns.

    Returns
    -------
    pandas.DataFrame
        Dataset with dates formatted as YYYY-MM-DD HH:MM:SS.
    """

    dams = dams.copy()

    # Columns containing Unix timestamps
    date_columns = ["ELEV_DATE", "TW_ELEV_DATE", "OUTFLOW_DATE"]

    for column in date_columns:
        # Convert milliseconds to readable UTC dates
        dams[column] = pd.to_datetime(
            dams[column], unit="ms", errors="coerce", utc=True)

    return dams


def remove_hydropower(dams):
    """
    Match CWMS dams to the National Inventory of Dams
    and exclude records listing hydroelectric purposes.

    Unmatched dams and dams with unknown purposes are
    excluded rather than assumed to be non-hydropower.

    Parameters
    ----------
    dams : pandas.DataFrame
        Cleaned CWMS dam records.

    Returns
    -------
    pandas.DataFrame
        Records with matched NID information and no
        listed hydroelectric purpose.
    """

    if dams.empty:
        return dams.copy()

    url = (
        "https://geospatial.sec.usace.army.mil/dls/rest/"
        "services/NID/National_Inventory_of_Dams_Public_Service/"
        "FeatureServer/0/query"
    )

    ids = dams["NIDID"].drop_duplicates().tolist()
    records = []

    # Query NID in groups to keep requests manageable
    for i in range(0, len(ids), 50):
        group = ids[i:i + 50]

        quoted = [
            "'" + dam_id.replace("'", "''") + "'"
            for dam_id in group
        ]

        params = {
            "where": "NIDID IN (" + ",".join(quoted) + ")",
            "outFields": "NIDID,PURPOSES",
            "returnGeometry": "false",
            "f": "json"
        }

        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

        if "error" in data:
            raise RuntimeError(data["error"])

        for feature in data.get("features", []):
            records.append(feature["attributes"])

    nid = pd.DataFrame(records, columns=["NIDID", "PURPOSES"])

    if nid.empty:
        print("WARNING: No NID identifiers matched.")
        return dams.iloc[0:0].copy()

    nid["NIDID"] = nid["NIDID"].astype(str).str.strip()

    # Report matching before removing hydroelectric dams
    matches = dams["NIDID"].isin(nid["NIDID"]).sum()
    print("\nRecords matched to NID:", matches)

    # Remove missing or blank purposes
    nid = nid.dropna(subset=["PURPOSES"]).copy()
    nid = nid[nid["PURPOSES"].str.strip() != ""]

    print("\nExample NID purpose values:")
    print(nid["PURPOSES"].value_counts().head(10))

    # Exclude dams listing hydroelectric generation
    hydro = nid["PURPOSES"].str.contains(
        "Hydroelectric", case=False, na=False
    )

    nid = nid[~hydro]

    # Prevent duplicate NID entries from multiplying rows
    nid = nid.drop_duplicates(subset="NIDID")

    # Keep only dams that matched a non-hydropower NID entry
    dams = dams.merge(nid, on="NIDID", how="inner")

    return dams.reset_index(drop=True)



def find_head(dams):
    """
    Calculate gross hydraulic head from water elevations.

    H = abs(CUR_ELEV - TW_ELEV)

    Parameters
    ----------
    dams : pandas.DataFrame
        Cleaned and filtered dam dataset.

    Returns
    -------
    pandas.DataFrame
        Dataset with an additional H column in the
        original elevation units.
    """

    dams = dams.copy()

    dams["H"] = np.abs(
        dams["CUR_ELEV"] - dams["TW_ELEV"]
    )

    return dams



def get_flow(dams):
    """
    Extract current outflow for each remaining dam.

    Parameters
    ----------
    dams : pandas.DataFrame
        Cleaned and filtered dam dataset.

    Returns
    -------
    pandas.DataFrame
        Dataset with Q representing current outflow,
        in the original flow units.
    """

    dams = dams.copy()

    dams["Q"] = dams["CUR_OUTFLOW"]

    return dams


# -------------------------------------------------------
# Main script
# -------------------------------------------------------
if __name__ == "__main__": #checks to make sure the script is being run directly, not imported
    # Step 1: Download original data
    dams = get_dams()

    # Step 2: Clean Data
    dams = clean_dams(dams)
    print("\nAfter cleaning:", len(dams))

    # Step 4: Convert timestamps into readable dates
    dams = convert_dates(dams)

    # Step 5: Remove dams with hydropower purpose
    dams = remove_hydropower(dams)

    # Step 6: Calculate head and extract discharge
    dams = find_head(dams)
    dams = get_flow(dams)

    # Step 7: Display the results
    display_columns = [
        "NIDID", "PUBLIC_NAME", "LOCATION_KIND_ID",
        "H", "Q", "UNIT_ID_ELEV", "UNIT_ID_FLOW",
        "PURPOSES"
    ]

    # Only select columns actually present
    display_columns = [
        col for col in display_columns if col in dams.columns
    ]

    #Print the first few entries of the dataset
    print("\nFinal dataset:")
    print(dams[display_columns].head(25))
    # Show number of dams we can analyze
    print("\nFinal number of dams:", len(dams))

    # Save the resulting dataset if any records remain
    if not dams.empty:
        dams.to_csv("non_hydropower_dams.csv", index=False)
        print("\nSaved to non_hydropower_dams.csv")
    else:
        print("\nNo complete non-hydropower records found.")
        print("Review the diagnostics to identify the limiting field.")
