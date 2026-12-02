import matplotlib.pyplot as plt


def plot_conditions_vs_power(dams):
    """Plot each dam's power output against its head and flow.

    The function uses the existing "Power (MW)", "H", and "Q" columns.
    It creates two side-by-side scatter plots because head and flow use
    different units. Both plots use linear axes with evenly spaced ticks.
    """
    required_columns = ["H", "Q", "Power (MW)"]
    missing_columns = [
        column for column in required_columns if column not in dams.columns
    ]
    if missing_columns:
        raise ValueError(
            "The dams dataframe is missing required columns: "
            + ", ".join(missing_columns)
        )

    # Plot power against head and flow separately so their units stay clear.
    plt.figure(figsize=(12, 6))

    plt.subplot(1, 2, 1)
    plt.scatter(dams["Power (MW)"], dams["H"], alpha=0.6)
    plt.title("Head Height vs. Power")
    plt.xlabel("Potential Hydroelectric Power (MW)")
    plt.ylabel("Head Height (ft)")
    plt.grid(True, alpha=0.3)

    plt.subplot(1, 2, 2)
    plt.scatter(dams["Power (MW)"], dams["Q"], alpha=0.6)
    plt.title("Flow Rate vs. Power")
    plt.xlabel("Potential Hydroelectric Power (MW)")
    plt.ylabel("Flow Rate (cfs)")
    plt.grid(True, alpha=0.3)

    plt.suptitle("Dam Conditions Compared with Potential Power Output")
    plt.tight_layout()
    plt.savefig("dam_conditions_vs_power.png", dpi=200)
    plt.show()

from DataAnalysis import load_dams, select_turbine, calculate_power, check_power_limits

dams = load_dams("non_hydropower_dams.csv")
dams = select_turbine(dams)
dams = calculate_power(dams)
dams = check_power_limits(dams)

plot_conditions_vs_power(dams)

