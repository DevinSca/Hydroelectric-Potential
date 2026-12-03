
import pandas as pd
import numpy as np


# --------------------------------------------------
# Function 1: Load and clean dam data
# --------------------------------------------------

def load_dams(filename):
    """
    Loads dam data from a CSV file and keeps the
    dam ID, name, flow rate (cfs), and head (ft).
    """

    # Read the CSV file into a dataframe
    dams = pd.read_csv(filename)

    # Keep only the necessary columns
    dams = dams[["NIDID", "PUBLIC_NAME", "Q", "H"]].copy()

    # Rename PUBLIC_NAME to Name
    dams = dams.rename(columns={"PUBLIC_NAME": "Name"})

    # Convert Q and H to numerical values
    dams["Q"] = pd.to_numeric(dams["Q"], errors="coerce")
    dams["H"] = pd.to_numeric(dams["H"], errors="coerce")

    # Remove dams with missing information
    dams = dams.dropna(subset=["NIDID", "Name", "Q", "H"])

    # Remove dams with zero or negative flow or head
    dams = dams[(dams["Q"] > 0) & (dams["H"] > 0)]

    return dams


# --------------------------------------------------
# Function 2: Select the most efficient turbine
# --------------------------------------------------

def select_turbine(dams):
    """
    Selects the highest-efficiency turbine that
    satisfies each dam's head and flow limits.
    """

    # Create lists to store turbine selections
    turbines = []
    efficiencies = []

    # Loop through each dam
    for index, dam in dams.iterrows():

        Q = dam["Q"]  # Flow rate in cfs
        H = dam["H"]  # Head in ft

        # Check Pelton turbine first (97% efficiency)
        if Q <= 1765 and H <= 5905:
            turbine = "Pelton"
            efficiency = 0.97

        # Check Axial/Propeller turbine (94%)
        elif Q <= 1000000 and H <= 220:
            turbine = "Axial/Propeller"
            efficiency = 0.94

        # Check Francis turbine (90%)
        elif Q <= 1000000 and H <= 15000:
            turbine = "Francis"
            efficiency = 0.90

        # No turbine meets the constraints
        else:
            turbine = "None"
            efficiency = 0.0

        # Store the turbine and efficiency
        turbines.append(turbine)
        efficiencies.append(efficiency)

    # Add turbine information to the dataframe
    dams = dams.copy()
    dams["Turbine"] = turbines
    dams["Efficiency"] = efficiencies

    return dams


# --------------------------------------------------
# Function 3: Calculate turbine power output
# --------------------------------------------------

def calculate_power(dams):
    """
    Calculates turbine power output in watts using
    flow rate (cfs), head (ft), and efficiency.
    """

    # Constants in English customary units
    rho = 1.94       # Water density in slugs/ft^3
    g = 32.174       # Gravity in ft/s^2

    # Conversion from ft*lbf/s to watts
    conversion = 1.35582

    # Calculate turbine power in watts
    dams = dams.copy()

    dams["Power (W)"] = (
        rho * g * dams["H"] * dams["Q"]
        * dams["Efficiency"] * conversion
    )

    # Convert watts to megawatts
    dams["Power (MW)"] = dams["Power (W)"] / (1000*1000)

    return dams


def check_power_limits(dams):
    """
    Checks turbine power limits and switches turbines
    if another turbine can generate more power.
    Otherwise, caps power at the turbine's maximum.
    """

    # Turbine specifications: efficiency, max power (kW),
    # max flow (cfs), max head (ft)
    turbines = {
        "Pelton": [0.97, 435000, 1765, 5905],
        "Axial/Propeller": [0.94, 200000, 1000000, 220],
        "Francis": [0.90, 750000, 1000000, 15000]
    }

    # Constants for calculating power in watts
    rho = 1.94
    g = 32.174
    conversion = 1.35582

    # Create a copy of the dataframe
    dams = dams.copy()

    # Loop through each dam
    for index, dam in dams.iterrows():

        Q = dam["Q"]
        H = dam["H"]
        current_turbine = dam["Turbine"]

        # Skip dams without a valid turbine
        if current_turbine == "None":
            continue

        # Find the current turbine's maximum power
        max_power = turbines[current_turbine][1] * 1000

        # Check whether calculated power exceeds the limit
        if dam["Power (W)"] > max_power:

            # Start with the current turbine's capped power
            best_power = max_power
            best_turbine = current_turbine
            best_efficiency = dam["Efficiency"]

            # Check all other turbine options
            for turbine, specs in turbines.items():

                efficiency = specs[0]
                power_limit = specs[1] * 1000
                max_flow = specs[2]
                max_head = specs[3]

                # Check head and flow restrictions
                if Q <= max_flow and H <= max_head:

                    # Calculate power for this turbine
                    power = (
                        rho * g * H * Q
                        * efficiency * conversion
                    )

                    # Cap power at turbine's maximum
                    power = min(power, power_limit)

                    # Switch only if more power is generated
                    if power > best_power:
                        best_power = power
                        best_turbine = turbine
                        best_efficiency = efficiency

            # Update the dataframe with the best option
            dams.loc[index, "Turbine"] = best_turbine
            dams.loc[index, "Efficiency"] = best_efficiency
            dams.loc[index, "Power (W)"] = best_power
            dams.loc[index, "Power (MW)"] = best_power / 1_000_000

    return dams

# --------------------------------------------------
# Function 4: Find the three highest-power dams
# --------------------------------------------------

def top_three_dams(dams):
    """
    Finds the three dams with the highest calculated
    turbine power output.
    """

    # Sort dams from highest to lowest power
    top_three = dams.sort_values(
        by="Power (W)", ascending=False
    ).head(3)

    # Keep only the requested information
    top_three = top_three[
        ["Name", "H", "Q", "Turbine", "Power (MW)"]
    ]

    return top_three


# --------------------------------------------------
# Main script
# --------------------------------------------------
if __name__ == "__main__": #checks to make sure the script is being run directly, not imported

    # Load dam data
    dams = load_dams("non_hydropower_dams.csv")

    # Select the most efficient turbine
    dams = select_turbine(dams)

    # Calculate initial power output
    dams = calculate_power(dams)

    # Check power limits and switch turbines if beneficial
    dams = check_power_limits(dams)

    # Find the three dams with the highest power output
    top_three = top_three_dams(dams)

    # Display results
    dams.to_csv("dam_power.csv", index=False)
    print("Top Three Dams by Power Output:")
    print(top_three.to_string(index=False))
    print(dams)