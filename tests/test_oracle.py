import unittest
import math

from qrisp import QuantumFloat, h
from qrisp.grover import diffuser

from src.oracle import oracle


class TestOracle(unittest.TestCase):

    def test_phase_marking(self):
        """Verify that the oracle marks the correct key."""

        key = QuantumFloat(8)
        h(key)

        oracle(key, 0xB2, 0x62)
        diffuser(key)

        results = key.get_measurement()

        expected_probability = math.sin(
            3 * math.asin(1 / math.sqrt(256))
        ) ** 2

        self.assertAlmostEqual(
            results.get(0x6D, 0),
            expected_probability,
            delta=0.0001,
        )

        self.assertEqual(max(results, key=results.get), 0x6D)

    def test_auxiliary_register_cleanup(self):
        """Verify that auxiliary registers are released."""

        key = QuantumFloat(8)
        h(key)

        initial_count = len(key.qs.qv_list)

        oracle(key, 0xB2, 0x62)

        self.assertEqual(
            len(key.qs.qv_list),
            initial_count,
        )

    def test_invalid_ciphertext(self):
        """Reject ciphertext outside the 8-bit range."""

        key = QuantumFloat(8)

        with self.assertRaises(ValueError):
            oracle(key, 0xB2, 256)


if __name__ == "__main__":
    unittest.main()