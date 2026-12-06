"""Visualization of MiniFeistel-8 quantum simulation results."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
from qrisp import QuantumFloat, h, multi_measurement
from src.quantum_cipher import quantum_encrypt_with_key


OUTPUT_DIR = Path("results/figures")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def save_figure(fig, filename):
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


def plot_key_distribution():
    plaintext = 0b10110010

    key_register = QuantumFloat(8)
    h(key_register)

    left, right = quantum_encrypt_with_key(
        plaintext,
        key_register,
    )

    distribution = multi_measurement(
        [key_register, left, right]
    )

    keys = list(range(256))
    probabilities = [0.0] * 256

    for (key, _, _), probability in distribution.items():
        probabilities[key] += probability

    fig, ax = plt.subplots(figsize=(12, 4))

    ax.bar(
        keys,
        probabilities,
        color="#2563eb",
        width=0.8,
    )

    ax.axhline(
        1 / 256,
        color="#dc2626",
        linestyle="--",
        label="Theoretical probability (1/256)",
    )

    ax.set_title("Key probability distribution after encryption")
    ax.set_xlabel("Key value")
    ax.set_ylabel("Probability")
    ax.set_xlim(-1, 256)
    ax.set_ylim(0, 0.005)
    ax.legend()
    ax.grid(axis="y", alpha=0.2)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    save_figure(fig, "key_superposition_distribution")


def plot_circuit_resources():
    plaintext = 0b10110010

    key_register = QuantumFloat(8)

    quantum_encrypt_with_key(
        plaintext,
        key_register,
    )

    circuit = key_register.qs()
    gate_counts = circuit.count_ops()

    # Gate counts
    labels = ["X", "CNOT", "Toffoli"]

    counts = [
        gate_counts.get("x", 0),
        gate_counts.get("cx", 0),
        gate_counts.get("2cx", 0),
    ]

    fig, ax = plt.subplots(figsize=(7, 5))

    bars = ax.bar(
        labels,
        counts,
        color=["#93c5fd", "#2563eb", "#1e3a8a"],
    )

    ax.bar_label(bars, padding=4)
    ax.set_title("Quantum gate count")
    ax.set_ylabel("Number of gates")
    ax.set_ylim(0, max(counts) * 1.2)
    ax.grid(axis="y", alpha=0.2)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    save_figure(fig, "quantum_gate_counts")

    # Circuit depth
    depths = [
        circuit.depth(transpile=False),
        circuit.depth(transpile=True),
    ]

    fig, ax = plt.subplots(figsize=(7, 5))

    bars = ax.bar(
        ["Logical", "Transpiled"],
        depths,
        color=["#2563eb", "#1e3a8a"],
    )

    ax.bar_label(bars, padding=4)
    ax.set_title("Quantum circuit depth")
    ax.set_ylabel("Number of layers")
    ax.set_ylim(0, max(depths) * 1.2)
    ax.grid(axis="y", alpha=0.2)
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    save_figure(fig, "quantum_circuit_depth")


if __name__ == "__main__":
    plot_key_distribution()
    plot_circuit_resources()

    print(f"All figures saved to {OUTPUT_DIR}")