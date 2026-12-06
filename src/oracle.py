from qrisp import control, x, z

from src.quantum_cipher import (
    quantum_encrypt_with_key,
    quantum_decrypt_with_key,
    xor_constant,
)


def oracle(key_register, plaintext, expected_ciphertext):
    """Mark keys matching the known plaintext-ciphertext pair."""

    if not 0 <= expected_ciphertext <= 0xFF:
        raise ValueError("Ciphertext must be an 8-bit integer.")

    # Compute ciphertext using the quantum key register
    left, right = quantum_encrypt_with_key(plaintext, key_register)

    expected_left = (expected_ciphertext >> 4) & 0xF
    expected_right = expected_ciphertext & 0xF

    # Map the expected ciphertext to the all-ones state
    xor_constant(left, expected_left ^ 0xF)
    xor_constant(right, expected_right ^ 0xF)

    # Mark matching ciphertexts by a phase flip
    ciphertext_qubits = (
        [left[bit] for bit in range(4)]
        + [right[bit] for bit in range(4)]
    )

    with control(ciphertext_qubits[:-1]):
        z(ciphertext_qubits[-1])

    # Restore the original ciphertext representation
    xor_constant(left, expected_left ^ 0xF)
    xor_constant(right, expected_right ^ 0xF)

    # Reverse encryption
    left, right = quantum_decrypt_with_key(
        left, right, key_register
    )

    # Reset auxiliary registers to zero
    xor_constant(left, (plaintext >> 4) & 0xF)
    xor_constant(right, plaintext & 0xF)

    # Release auxiliary registers
    left.delete()
    right.delete()
