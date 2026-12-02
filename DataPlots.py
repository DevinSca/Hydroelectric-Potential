
import matplotlib.pyplot as plt

# Import the functions from your group member's script
from DataAnalysis import (
    load_dams,
    select_turbine,
    calculate_power,
    check_power_limits
)


# --------------------------------------------------
# Function 1: Plot the top 10 dams by power output
# --------------------------------------------------

def plot_top_10_dams():
    """
    Creates a horizontal bar graph showing the 10 dams
    with the highest potential hydroelectric power output.

    This function gets the data from PullCleanData.py,
    so no data needs to be passed into it manually.
    """

    # Load and clean the dam data
    dams = load_dams("non_hydropower_dams.csv")

    # Select a turbine for each dam
    dams = select_turbine(dams)

    # Calculate the potential power output
    dams = calculate_power(dams)

    # Check turbine power limits
    dams = check_power_limits(dams)

    # Find the 10 dams with the highest power output
    top_10 = dams.nlargest(10, "Power (MW)")

    # Sort values so the highest-power dam appears at the top
    top_10 = top_10.sort_values("Power (MW)")

    # Create a horizontal bar graph
    plt.figure(figsize=(11, 6))

    plt.barh(top_10["Name"], top_10["Power (MW)"])

    # Label the graph
    plt.xlabel("Potential Hydroelectric Power (MW)")
    plt.ylabel("Dam Name")
    plt.title("Top 10 Dams by Potential Hydroelectric Power")

    # Add vertical grid lines
    plt.grid(axis="x", alpha=0.3)

    # Make sure labels fit inside the figure
    plt.tight_layout()

    #plt.savefig("top_10_dams.png")
    # Display the graph
    plt.show()

# --------------------------------------------------
# Function 2: Compare hydraulic head to power output
# --------------------------------------------------

def plot_head_vs_power(dams):
    """
    Compares hydraulic head to calculated power.
    Different colors represent different turbines.
    """

    plt.figure(figsize=(10, 6))

    for turbine, group in dams.groupby("Turbine"):
        plt.scatter(
            group["H"],
            group["Power (MW)"],
            label=turbine,
            alpha=0.6
        )

    plt.xlabel("Hydraulic Head (ft)")
    plt.ylabel("Potential Power (MW)")
    plt.title("Hydraulic Head vs. Potential Power")

    # Log scale spreads out large differences in head
    plt.xscale("log")

    plt.legend(title="Turbine Type")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    #plt.savefig("head_vs_power.png")
    plt.show()



# --------------------------------------------------
# Function 3: Compare flow rate to power output
# --------------------------------------------------

def plot_flow_vs_power(dams):
    """
    Compares water flow rate to calculated power.
    Different colors represent different turbines.
    """

    plt.figure(figsize=(10, 6))

    for turbine, group in dams.groupby("Turbine"):
        plt.scatter(
            group["Q"],
            group["Power (MW)"],
            label=turbine,
            alpha=0.6
        )

    plt.xlabel("Flow Rate (cfs)")
    plt.ylabel("Potential Power (MW)")
    plt.title("Flow Rate vs. Potential Power")

    # Log scale spreads out large differences in flow
    plt.xscale("log")

    plt.legend(title="Turbine Type")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    #plt.savefig("flow_vs_power.png")
    plt.show()



# --------------------------------------------------
# Function 4: Count how often each turbine is selected
# --------------------------------------------------

def plot_turbine_distribution(dams):
    """
    Creates a bar graph showing the number of dams
    assigned to each turbine type.

    Uses the Turbine column created by DataAnalysis.py.
    """

    # Count how many dams use each turbine
    turbine_counts = dams["Turbine"].value_counts()

    plt.figure(figsize=(9, 6))

    # Turbine names on x-axis, number of dams on y-axis
    plt.bar(turbine_counts.index, turbine_counts.values)

    plt.xlabel("Turbine Type")
    plt.ylabel("Number of Dams")
    plt.title("Distribution of Selected Turbine Types")

    plt.tight_layout()
    #plt.savefig("turbine_distribution.png")
    plt.show()


# --------------------------------------------------
# Function 5: Combined flow and head vs. power
# --------------------------------------------------

def plot_combined_vs_power(dams):
    """
    Compares the product of flow rate and head
    against calculated potential power output.

    Since power depends on Q * H, this graph
    should show a clearer relationship.
    """

    # Create a copy so the original data is unchanged
    dams = dams.copy()

    # Multiply flow rate by hydraulic head
    dams["QH"] = dams["Q"] * dams["H"]

    plt.figure(figsize=(10, 6))

    for turbine, group in dams.groupby("Turbine"):
        plt.scatter(
            group["QH"],
            group["Power (MW)"],
            label=turbine,
            alpha=0.6
        )

    plt.xlabel("Flow Rate × Hydraulic Head (cfs·ft)")
    plt.ylabel("Potential Power (MW)")
    plt.title("Combined Flow and Head vs. Potential Power")

    plt.legend(title="Turbine Type")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    #plt.savefig("combined_flow_and_head_vs_power.png")
    plt.show()

if __name__ == "__main__":

    # Get the dam data and calculate power
    dams = load_dams("non_hydropower_dams.csv")
    dams = select_turbine(dams)
    dams = calculate_power(dams)
    dams = check_power_limits(dams)

    # Generate the three graphs
    plot_top_10_dams()
    plot_head_vs_power(dams)
    plot_flow_vs_power(dams)
    plot_turbine_distribution(dams)
    plot_combined_vs_power(dams)