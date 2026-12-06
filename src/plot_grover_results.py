import csv
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt

from src.cipher import encrypt
from src.brute_force import brute_force
from src.grover_search import grover_search


OUTPUT_DIR = Path("results/figures")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.size": 12,
    "axes.titlesize": 14,
    "axes.labelsize": 12,
    "figure.dpi": 150,
})


def save_figure(fig, name):
    """Save a figure in PNG and SVG formats."""

    fig.tight_layout()

    for extension in ("png", "svg"):
        fig.savefig(
            OUTPUT_DIR / f"{name}.{extension}",
            bbox_inches="tight",
            dpi=300,
        )

    plt.close(fig)


def plot_key_space_distribution():
    """Visualize the number of matching keys."""

    distribution = Counter()

    for plaintext in range(256):
        ciphertext_counts = Counter(
            encrypt(plaintext, key)
            for key in range(256)
        )

        for ciphertext in range(256):
            distribution[ciphertext_counts[ciphertext]] += 1

    counts = sorted(distribution)
    percentages = [
        distribution[count] / 65536 * 100
        for count in counts
    ]

    fig, ax = plt.subplots(figsize=(8, 5))

    bars = ax.bar(
        [str(count) for count in counts],
        percentages,
    )

    ax.bar_label(
        bars,
        labels=[f"{p:.2f}%" for p in percentages],
        padding=5,
    )

    ax.set_xlabel("Number of matching keys")
    ax.set_ylabel("Plaintext-ciphertext pairs [%]")
    ax.set_title("Distribution of matching keys")
    ax.set_ylim(0, 65)
    ax.grid(axis="y", alpha=0.25)

    save_figure(fig, "key_space_distribution")


def plot_grover_distribution(
    plaintext,
    ciphertext,
    iterations,
    filename,
):
    """Compare initial and final key probabilities."""

    matching_keys = brute_force(plaintext, ciphertext)

    initial = grover_search(
        plaintext,
        ciphertext,
        iterations=0,
        exact=True,
    )

    final = grover_search(
        plaintext,
        ciphertext,
        iterations=iterations,
        exact=True,
    )

    keys = list(range(256))

    fig, ax = plt.subplots(figsize=(11, 5))

    ax.plot(
        keys,
        [initial[key] * 100 for key in keys],
        linestyle="--",
        label="Initial distribution",
    )

    ax.bar(
        keys,
        [final[key] * 100 for key in keys],
        width=1,
        label=f"After {iterations} iterations",
    )

    if matching_keys:
        ax.scatter(
            matching_keys,
            [final[key] * 100 for key in matching_keys],
            marker="o",
            label="Matching keys",
            zorder=3,
        )

    ax.set_xlabel("Key value")
    ax.set_ylabel("Probability [%]")

    ax.set_title(
        f"Grover search: {len(matching_keys)} matching keys"
    )

    ax.set_xlim(-2, 257)
    ax.set_ylim(
        0,
        max(
            max(initial.values()),
            max(final.values()),
        ) * 115,
    )

    ax.legend()
    ax.grid(axis="y", alpha=0.25)

    save_figure(fig, filename)


def plot_key_recovery_success():
    """Visualize success probabilities across experiments."""

    with open(
        "results/data/key_recovery_results.csv",
        newline="",
    ) as file:
        results = list(csv.DictReader(file))

    names = [
        row["scenario"].replace("_", " ")
        for row in results
    ]

    simulated = [
        float(row["success_probability"]) * 100
        for row in results
    ]

    theoretical = [
        float(row["theoretical_probability"]) * 100
        for row in results
    ]

    positions = list(range(len(results)))

    fig, ax = plt.subplots(figsize=(13, 6))

    ax.bar(
        positions,
        simulated,
        label="Simulated probability",
    )

    ax.scatter(
        positions,
        theoretical,
        marker="x",
        label="Theoretical probability",
        zorder=3,
    )

    ax.set_xticks(positions)
    ax.set_xticklabels(
        names,
        rotation=45,
        ha="right",
    )

    ax.set_ylabel("Success probability [%]")
    ax.set_title("Grover key recovery across 17 scenarios")
    ax.set_ylim(0, 110)
    ax.legend()
    ax.grid(axis="y", alpha=0.25)

    save_figure(fig, "key_recovery_success")


if __name__ == "__main__":
    plot_key_space_distribution()

    plot_grover_distribution(
        0xB2,
        0x62,
        12,
        "grover_single_solution",
    )

    plot_grover_distribution(
        0x00,
        0x00,
        4,
        "grover_multiple_solutions",
    )

    plot_grover_distribution(
        0x00,
        0x05,
        12,
        "grover_no_solution",
    )

    plot_key_recovery_success()

    print("Figures saved to results/figures/")
