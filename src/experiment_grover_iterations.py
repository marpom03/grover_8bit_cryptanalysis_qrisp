"""Analysis of Grover success probability as a function of iteration count."""

import csv
from pathlib import Path

from src.brute_force import brute_force
from src.grover_search import grover_search
from src.experiment_key_recovery import (
    theoretical_probability,
    optimal_iterations,
)

MAX_ITERATIONS = 30
KEY_SPACE_SIZE = 256

OUTPUT_DIR = Path("results/data")
OUTPUT_FILE = OUTPUT_DIR / "grover_iterations_results.csv"


SCENARIOS = [
    {
        "name": "single_solution",
        "plaintext": 0b10110010,
        "ciphertext": 0b01100010,
        "original_key": 0b01101101,
        "expected_matching_count": 1,
    },
    {
        "name": "multiple_solutions",
        "plaintext": 0b00000000,
        "ciphertext": 0b00000000,
        "original_key": 0b00000000,
        "expected_matching_count": 7,
    },
    {
        "name": "no_solution",
        "plaintext": 0b00000000,
        "ciphertext": 0b00000101,
        "original_key": None,
        "expected_matching_count": 0,
    },
]


def evaluate_scenario(scenario):
    """Evaluate one scenario for different Grover iteration counts."""

    name = scenario["name"]
    plaintext = scenario["plaintext"]
    ciphertext = scenario["ciphertext"]
    original_key = scenario["original_key"]

    matching_keys = brute_force(plaintext, ciphertext)
    matching_count = len(matching_keys)

    if matching_count != scenario["expected_matching_count"]:
        raise ValueError(
            f"Unexpected number of matching keys in scenario {name}"
        )

    if original_key is not None and original_key not in matching_keys:
        raise ValueError(
            f"Original key does not match scenario {name}"
        )

    results = []

    print(f"\n=== Scenario: {name} ===")
    print(f"Plaintext: {plaintext:08b}")
    print(f"Ciphertext: {ciphertext:08b}")
    print(f"Matching keys: {matching_count}")

    print(
        "Matching key values:",
        [f"{key:08b}" for key in matching_keys],
    )

    for iterations in range(MAX_ITERATIONS + 1):

        probabilities = grover_search(
            plaintext=plaintext,
            expected_ciphertext=ciphertext,
            iterations=iterations,
            exact=True,
        )

        if len(probabilities) != KEY_SPACE_SIZE:
            raise ValueError("Incomplete key probability distribution.")

        success_probability = sum(
            probabilities[key]
            for key in matching_keys
        )

        original_key_probability = (
            probabilities[original_key]
            if original_key is not None
            else None
        )

        expected_probability = theoretical_probability(
            matching_count,
            iterations,
        )

        absolute_error = abs(
            success_probability - expected_probability
        )

        total_probability = sum(probabilities.values())

        normalization_error = abs(
            1.0 - total_probability
        )
        uniform_distribution_deviation = max(
            abs(probability - 1 / KEY_SPACE_SIZE)
            for probability in probabilities.values()
        )

        theoretical_original_key_probability = (
            expected_probability / matching_count
            if original_key is not None and matching_count > 0
            else None
        )

        most_probable_key = max(
            probabilities,
            key=probabilities.get,
        )

        result = {
            "scenario": name,
            "plaintext": plaintext,
            "ciphertext": ciphertext,
            "original_key": original_key,
            "matching_count": matching_count,
            "matching_keys": "|".join(
                f"{key:08b}" for key in matching_keys
            ),
            "iterations": iterations,
            "success_probability": success_probability,
            "original_key_probability": original_key_probability,
            "theoretical_probability": expected_probability,
            "absolute_error": absolute_error,
            "total_probability": total_probability,
            "normalization_error": normalization_error,
            "uniform_distribution_deviation": uniform_distribution_deviation,
            "theoretical_original_key_probability": theoretical_original_key_probability,
            "most_probable_key": most_probable_key,
        }

        results.append(result)

        print(
            f"Iterations: {iterations:2d} | "
            f"Success: {success_probability:10.6%} | "
            f"Theory: {expected_probability:10.6%} | "
            f"Error: {absolute_error:.2e}"
        )

    return results


def save_results(results):
    """Save experimental results to a CSV file."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys()),
        )

        writer.writeheader()
        writer.writerows(results)


def print_summary(results):
    """Print a summary of the experimental results."""

    print("\n=== Experiment summary ===")

    for scenario in SCENARIOS:

        name = scenario["name"]

        scenario_results = [
            result
            for result in results
            if result["scenario"] == name
        ]

        matching_count = scenario_results[0]["matching_count"]

        max_error = max(
            result["absolute_error"]
            for result in scenario_results
        )

        max_normalization_error = max(
            result["normalization_error"]
            for result in scenario_results
        )

        print(f"\nScenario: {name}")
        print(f"Matching keys: {matching_count}")

        if matching_count > 0:

            best_result = max(
                scenario_results,
                key=lambda result: result["success_probability"],
            )

            print(
                "Best observed iteration count: "
                f"{best_result['iterations']}"
            )

            print(
                "Maximum success probability: "
                f"{best_result['success_probability']:.6%}"
            )

            first_optimal_iteration = optimal_iterations(matching_count)

            first_peak_result = next(
                result
                for result in scenario_results
                if result["iterations"] == first_optimal_iteration
            )

            print(
                "First optimal iteration count: "
                f"{first_optimal_iteration}"
            )

            print(
                "Success probability at first maximum: "
                f"{first_peak_result['success_probability']:.6%}"
            )

        else:
            print("No matching keys exist.")
            print("Success probability: 0%")
            max_uniform_deviation = max(
                result["uniform_distribution_deviation"]
                for result in scenario_results
            )

            print(
                "Maximum uniform distribution deviation: "
                f"{max_uniform_deviation:.2e}"
            )

        print(f"Maximum absolute error: {max_error:.2e}")

        print(
            "Maximum normalization error: "
            f"{max_normalization_error:.2e}"
        )

    print(f"\nTotal configurations: {len(results)}")
    print(f"Results saved to: {OUTPUT_FILE}")


def run_experiments():
    """Execute all Grover iteration experiments."""

    all_results = []

    for scenario in SCENARIOS:
        all_results.extend(
            evaluate_scenario(scenario)
        )

    save_results(all_results)
    print_summary(all_results)


if __name__ == "__main__":
    run_experiments()