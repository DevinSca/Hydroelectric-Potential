
import pandas as pd
import numpy as np
import requests


# -------------------------------------------------------
# Function 1: Download CWMS dam data
# -------------------------------------------------------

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
        "CUR_OUTFLOW_DAILY_AVG",
        "UNIT_ID_ELEV", "UNIT_ID_FLOW",
        "ELEV_DATE", "TW_ELEV_DATE", "OUTFLOW_DATE"
    ]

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

        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()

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


# -------------------------------------------------------
# Function 2: Examine missing data
# -------------------------------------------------------

def diagnose_dams(dams):
    """
    Print data availability and location-type diagnostics.

    Parameters
    ----------
    dams : pandas.DataFrame
        Original CWMS dataset.

    Returns
    -------
    None
    """

    required = [
        "NIDID", "CUR_ELEV", "TW_ELEV", "CUR_OUTFLOW"
    ]

    print("\nTotal CWMS records:", len(dams))

    print("\nNonmissing values by column:")
    print(dams[required + ["CUR_OUTFLOW_DAILY_AVG"]].notna().sum())

    print("\nMissing values by column:")
    print(dams[required].isna().sum())

    print("\nRecords with all four required fields:")
    print(len(dams.dropna(subset=required)))

    print("\nAvailable measurement combinations:")
    print(dams[required].notna().value_counts())

    print("\nLocation types:")
    print(dams["LOCATION_KIND_ID"].value_counts(dropna=False))

    print("\nMeasurements available by location type:")
    print(
        dams.groupby("LOCATION_KIND_ID")[
            ["CUR_ELEV", "TW_ELEV", "CUR_OUTFLOW"]
        ].count()
    )


# -------------------------------------------------------
# Function 3: Clean incomplete dam records
# -------------------------------------------------------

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


# -------------------------------------------------------
# Function 4: Exclude dams with hydropower
# -------------------------------------------------------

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


# -------------------------------------------------------
# Function 5: Calculate gross hydraulic head
# -------------------------------------------------------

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


# -------------------------------------------------------
# Function 6: Extract discharge
# -------------------------------------------------------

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

# Step 1: Download original data
dams = get_dams()

# Step 2: Diagnose missing data before cleaning
diagnose_dams(dams)

# Step 3: Remove incomplete records
dams = clean_dams(dams)
print("\nAfter cleaning:", len(dams))

# Step 4: Exclude dams listed as hydroelectric
dams = remove_hydropower(dams)
print("After hydropower filtering:", len(dams))

# Step 5: Calculate head and extract discharge
dams = find_head(dams)
dams = get_flow(dams)

# Step 6: Display the results
display_columns = [
    "NIDID", "PUBLIC_NAME", "LOCATION_KIND_ID",
    "H", "Q", "UNIT_ID_ELEV", "UNIT_ID_FLOW",
    "PURPOSES"
]

# Only select columns actually present
display_columns = [
    col for col in display_columns if col in dams.columns
]

print("\nFinal dataset:")
print(dams[display_columns].head(25))

print("\nFinal number of dams:", len(dams))

# Save the resulting dataset if any records remain
if not dams.empty:
    dams.to_csv("non_hydropower_dams.csv", index=False)
    print("\nSaved to non_hydropower_dams.csv")
else:
    print("\nNo complete non-hydropower records found.")
    print("Review the diagnostics to identify the limiting field.")
