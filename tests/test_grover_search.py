import unittest

from src.cipher import encrypt
from src.brute_force import brute_force
from src.grover_search import grover_search


class TestGroverSearch(unittest.TestCase):

    def test_known_key_recovery(self):
        """Recover the reference key using Grover's algorithm."""

        results = grover_search(0xB2, 0x62, iterations=12)

        self.assertEqual(max(results, key=results.get), 0x6D)
        self.assertGreater(results.get(0x6D, 0), 0.99)

    def test_zero_iterations(self):
        """Verify the initial uniform key distribution."""

        results = grover_search(0xB2, 0x62, iterations=0)

        self.assertEqual(len(results), 256)

        for probability in results.values():
            self.assertAlmostEqual(probability, 1 / 256)

    def test_consistency_with_brute_force(self):
        """Compare Grover's result with classical brute force."""

        plaintext = 0xB2
        ciphertext = encrypt(plaintext, 0x6D)

        classical_keys = brute_force(plaintext, ciphertext)
        quantum_results = grover_search(plaintext, ciphertext)

        recovered_key = max(
            quantum_results,
            key=quantum_results.get,
        )

        self.assertIn(recovered_key, classical_keys)

    def test_invalid_iterations(self):
        """Reject negative iteration counts."""

        with self.assertRaises(ValueError):
            grover_search(0xB2, 0x62, iterations=-1)


if __name__ == "__main__":
    unittest.main()
