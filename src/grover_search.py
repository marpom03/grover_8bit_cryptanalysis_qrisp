from qrisp import QuantumFloat, h
from qrisp.grover import diffuser

from src.oracle import oracle


def grover_search(plaintext, expected_ciphertext, iterations=12, exact=False):
    """Recover matching 8-bit keys using Grover's algorithm."""

    if not 0 <= plaintext <= 0xFF:
        raise ValueError("Plaintext must be an 8-bit integer.")

    if not 0 <= expected_ciphertext <= 0xFF:
        raise ValueError("Ciphertext must be an 8-bit integer.")

    if not isinstance(iterations, int) or iterations < 0:
        raise ValueError("Iterations must be a non-negative integer.")

    key_register = QuantumFloat(8)

    # Prepare a uniform superposition of all possible keys
    h(key_register)

    # Perform Grover iterations
    for _ in range(iterations):
        oracle(key_register, plaintext, expected_ciphertext)
        diffuser(key_register)

    # Retrieve probabilities directly from the statevector
    if exact:
        statevector = key_register.qs.statevector("function")

        return {
            key: float(abs(statevector({key_register: key})) ** 2)
            for key in range(256)
        }

    return key_register.get_measurement()


if __name__ == "__main__":
    plaintext = 0xB2
    expected_ciphertext = 0x62
    iterations = 12

    results = grover_search(
        plaintext,
        expected_ciphertext,
        iterations,
        exact=True,
    )

    print(f"Plaintext:  0x{plaintext:02X}")
    print(f"Ciphertext: 0x{expected_ciphertext:02X}")
    print(f"Iterations: {iterations}")
    print(f"Total probability: {sum(results.values()):.8f}")

    print("\nMost probable keys:")

    sorted_results = sorted(
        results.items(),
        key=lambda item: item[1],
        reverse=True,
    )

    for key, probability in sorted_results[:5]:
        print(
            f"Key: 0x{int(key):02X} "
            f"({int(key):08b}) | "
            f"Probability: {probability:.8%}"
        )