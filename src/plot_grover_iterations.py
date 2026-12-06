"""Visualization of Grover iteration experiments."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, PercentFormatter


INPUT_FILE = Path("results/data/grover_iterations_results.csv")
OUTPUT_DIR = Path("results/figures")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


SCENARIO_STYLES = {
    "single_solution": {
        "label": "Single solution (M = 1)",
        "color": "#2563eb",
    },
    "multiple_solutions": {
        "label": "Multiple solutions (M = 7)",
        "color": "#dc2626",
    },
    "no_solution": {
        "label": "No solution (M = 0)",
        "color": "#64748b",
    },
}


def load_results():
    """Load experimental results from the CSV file."""

    results = []

    with INPUT_FILE.open(encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            results.append({
                "scenario": row["scenario"],
                "iterations": int(row["iterations"]),
                "matching_count": int(row["matching_count"]),
                "success_probability": float(
                    row["success_probability"]
                ),
                "original_key_probability": (
                    float(row["original_key_probability"])
                    if row["original_key_probability"]
                    else None
                ),
                "theoretical_probability": float(
                    row["theoretical_probability"]
                ),
                "theoretical_original_key_probability": (
                    float(row["theoretical_original_key_probability"])
                    if row["theoretical_original_key_probability"]
                    else None
                ),
                "absolute_error": float(row["absolute_error"]),
                "normalization_error": float(
                    row["normalization_error"]
                ),
                "uniform_distribution_deviation": float(
                    row["uniform_distribution_deviation"]
                ),
            })

    return results


def get_scenario_results(results, scenario):
    """Return sorted results for a selected scenario."""

    return sorted(
        [
            row for row in results
            if row["scenario"] == scenario
        ],
        key=lambda row: row["iterations"],
    )


def save_figure(fig, filename):
    """Save a figure in PNG and SVG formats."""

    fig.tight_layout()

    fig.savefig(
        OUTPUT_DIR / f"{filename}.png",
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        OUTPUT_DIR / f"{filename}.svg",
        bbox_inches="tight",
    )

    plt.close(fig)


def configure_probability_axis(ax):
    """Configure a probability plot."""

    ax.set_xlabel("Number of Grover iterations")
    ax.set_ylabel("Probability")
    ax.set_xlim(0, 30)
    ax.set_ylim(-0.02, 1.05)

    ax.xaxis.set_major_locator(
        MaxNLocator(integer=True)
    )

    ax.yaxis.set_major_formatter(
        PercentFormatter(xmax=1)
    )

    ax.grid(alpha=0.2)


def plot_success_probability(results):
    """Compare success probabilities across all scenarios."""

    fig, ax = plt.subplots(figsize=(11, 6))

    for scenario, style in SCENARIO_STYLES.items():

        data = get_scenario_results(results, scenario)

        ax.plot(
            [row["iterations"] for row in data],
            [row["success_probability"] for row in data],
            color=style["color"],
            label=style["label"],
            linewidth=2,
            marker="o",
            markersize=4,
        )

    # Highlight the first probability maxima
    ax.axvline(
        12,
        color=SCENARIO_STYLES["single_solution"]["color"],
        linestyle="--",
        alpha=0.5,
    )

    ax.axvline(
        4,
        color=SCENARIO_STYLES["multiple_solutions"]["color"],
        linestyle="--",
        alpha=0.5,
    )

    ax.annotate(
        "First maximum: 12 iterations",
        xy=(12, 0.99994516),
        xytext=(13, 0.82),
        color=SCENARIO_STYLES["single_solution"]["color"],
        arrowprops={
            "arrowstyle": "->",
            "color": SCENARIO_STYLES["single_solution"]["color"],
        },
    )

    ax.annotate(
        "First maximum: 4 iterations",
        xy=(4, 0.99428010),
        xytext=(0.5, 0.72),
        color=SCENARIO_STYLES["multiple_solutions"]["color"],
        arrowprops={
            "arrowstyle": "->",
            "color": SCENARIO_STYLES["multiple_solutions"]["color"],
        },
    )

    ax.set_title(
        "Grover success probability vs. number of iterations"
    )

    configure_probability_axis(ax)

    ax.legend(loc="lower right")

    save_figure(
        fig,
        "grover_iterations_success",
    )


def plot_theoretical_comparison(results):
    """Compare simulated and theoretical probabilities."""

    fig, ax = plt.subplots(figsize=(11, 6))

    for scenario in [
        "single_solution",
        "multiple_solutions",
    ]:

        data = get_scenario_results(results, scenario)
        style = SCENARIO_STYLES[scenario]

        iterations = [
            row["iterations"] for row in data
        ]

        ax.plot(
            iterations,
            [row["theoretical_probability"] for row in data],
            color=style["color"],
            linewidth=2,
            label=f'{style["label"]} – theory',
        )

        ax.scatter(
            iterations,
            [row["success_probability"] for row in data],
            facecolors="none",
            edgecolors=style["color"],
            s=35,
            zorder=3,
            label=f'{style["label"]} – simulation',
        )

    ax.set_title(
        "Comparison of theoretical and simulated probabilities"
    )

    configure_probability_axis(ax)

    ax.legend(loc="lower right")

    save_figure(
        fig,
        "grover_iterations_theory",
    )


def plot_original_key_probability(results):
    """Compare original-key recovery probabilities."""

    fig, ax = plt.subplots(figsize=(11, 6))

    for scenario in [
        "single_solution",
        "multiple_solutions",
    ]:

        data = get_scenario_results(results, scenario)
        style = SCENARIO_STYLES[scenario]

        ax.plot(
            [row["iterations"] for row in data],
            [row["original_key_probability"] for row in data],
            color=style["color"],
            linewidth=2,
            marker="o",
            markersize=4,
            label=style["label"],
        )

    ax.axhline(
        1 / 7,
        color=SCENARIO_STYLES["multiple_solutions"]["color"],
        linestyle="--",
        alpha=0.6,
        label="Theoretical limit for M = 7 (1/7)",
    )

    ax.set_title(
        "Probability of recovering the original encryption key"
    )

    configure_probability_axis(ax)

    ax.legend(loc="upper right")

    save_figure(
        fig,
        "grover_iterations_original_key",
    )


def plot_absolute_error(results):
    """Visualize absolute error relative to Grover theory."""

    fig, ax = plt.subplots(figsize=(11, 5))

    for scenario, style in SCENARIO_STYLES.items():

        data = get_scenario_results(results, scenario)

        ax.plot(
            [row["iterations"] for row in data],
            [row["absolute_error"] for row in data],
            color=style["color"],
            linewidth=1.8,
            marker="o",
            markersize=3,
            label=style["label"],
        )

    ax.set_title(
        "Absolute error between simulation and theory"
    )

    ax.set_xlabel("Number of Grover iterations")
    ax.set_ylabel("Absolute probability error")
    ax.set_xlim(0, 30)
    ax.set_ylim(bottom=0)

    ax.ticklabel_format(
        axis="y",
        style="sci",
        scilimits=(0, 0),
    )

    ax.xaxis.set_major_locator(
        MaxNLocator(integer=True)
    )

    ax.grid(alpha=0.2)
    ax.legend()

    save_figure(
        fig,
        "grover_iterations_error",
    )


def plot_normalization_error(results):
    """Visualize numerical normalization errors."""

    fig, ax = plt.subplots(figsize=(11, 5))

    for scenario, style in SCENARIO_STYLES.items():

        data = get_scenario_results(results, scenario)

        ax.plot(
            [row["iterations"] for row in data],
            [row["normalization_error"] for row in data],
            color=style["color"],
            linewidth=1.8,
            marker="o",
            markersize=3,
            label=style["label"],
        )

    ax.set_title(
        "Probability distribution normalization error"
    )

    ax.set_xlabel("Number of Grover iterations")
    ax.set_ylabel("Normalization error")
    ax.set_xlim(0, 30)
    ax.set_ylim(bottom=0)

    ax.ticklabel_format(
        axis="y",
        style="sci",
        scilimits=(0, 0),
    )

    ax.xaxis.set_major_locator(
        MaxNLocator(integer=True)
    )

    ax.grid(alpha=0.2)
    ax.legend()

    save_figure(
        fig,
        "grover_iterations_normalization",
    )


def main():
    """Generate all Grover iteration figures."""

    results = load_results()

    plot_success_probability(results)
    plot_theoretical_comparison(results)
    plot_original_key_probability(results)
    plot_absolute_error(results)
    plot_normalization_error(results)

    print(f"All figures saved to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()