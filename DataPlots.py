
import matplotlib.pyplot as plt

# Import the functions from your group member's script
from DataAnalysis import (
    load_dams,
    select_turbine,
    calculate_power,
    check_power_limits
)


# --------------------------------------------------
# Function: Plot the top 10 dams by power output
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

    # Display the graph
    plt.show()
