import csv
import math
import random
from pathlib import Path

from src.cipher import encrypt
from src.brute_force import brute_force
from src.grover_search import grover_search


def theoretical_probability(matching_count, iterations):
    """Calculate the theoretical Grover success probability."""

    theta = math.asin(math.sqrt(matching_count / 256))
    return math.sin((2 * iterations + 1) * theta) ** 2


def optimal_iterations(matching_count):
    """Select the iteration count near the first maximum."""

    if matching_count == 0:
        return 12

    theta = math.asin(math.sqrt(matching_count / 256))
    return max(0, round(math.pi / (4 * theta) - 0.5))


def build_cases():
    """Prepare reproducible experimental scenarios."""

    cases = [
        ("reference", 0xB2, 0x6D),
        ("zero_key", 0xB2, 0x00),
        ("maximum_key", 0xB2, 0xFF),
        ("zero_plaintext", 0x00, 0x6D),
        ("maximum_plaintext", 0xFF, 0x6D),
        ("multiple_solutions", 0x00, 0x00),
    ]

    rng = random.Random(42)

    for index in range(10):
        cases.append((
            f"random_{index + 1:02d}",
            rng.randrange(256),
            rng.randrange(256),
        ))

    return cases


def run_case(name, plaintext, original_key, ciphertext):
    """Evaluate Grover for a single plaintext-ciphertext pair."""

    matching_keys = brute_force(plaintext, ciphertext)
    matching_count = len(matching_keys)

    iterations = optimal_iterations(matching_count)

    probabilities = grover_search(
        plaintext,
        ciphertext,
        iterations=iterations,
        exact=True,
    )

    success_probability = sum(
        probabilities[key]
        for key in matching_keys
    )

    expected_probability = theoretical_probability(
        matching_count,
        iterations,
    )

    most_probable_key = max(
        probabilities,
        key=probabilities.get,
    )

    original_key_probability = (
        probabilities[original_key]
        if original_key is not None
        else None
    )

    return {
        "scenario": name,
        "plaintext": plaintext,
        "ciphertext": ciphertext,
        "original_key": original_key,
        "matching_count": matching_count,
        "matching_keys": "|".join(
            f"0x{key:02X}" for key in matching_keys
        ),
        "iterations": iterations,
        "most_probable_key": most_probable_key,
        "success_probability": success_probability,
        "original_key_probability": original_key_probability,
        "theoretical_probability": expected_probability,
        "absolute_error": abs(
            success_probability - expected_probability
        ),
        "total_probability": sum(probabilities.values()),
    }


def run_experiments():
    """Execute and save all key recovery experiments."""

    results = []

    for name, plaintext, key in build_cases():
        ciphertext = encrypt(plaintext, key)

        result = run_case(
            name,
            plaintext,
            key,
            ciphertext,
        )

        results.append(result)

    # Unreachable ciphertext
    results.append(
        run_case("no_solution", 0x00, None, 0x05)
    )

    output_dir = Path("results/data")
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "key_recovery_results.csv"

    with output_file.open("w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0].keys()),
        )

        writer.writeheader()
        writer.writerows(results)

    print("Grover key recovery experiments\n")

    for result in results:
        print(
            f"{result['scenario']:20s} | "
            f"P=0x{result['plaintext']:02X} | "
            f"C=0x{result['ciphertext']:02X} | "
            f"M={result['matching_count']} | "
            f"r={result['iterations']:2d} | "
            f"Success={result['success_probability']:.6%} | "
            f"Error={result['absolute_error']:.2e}"
        )

    print(f"\nResults saved to: {output_file}")


if __name__ == "__main__":
    run_experiments()
