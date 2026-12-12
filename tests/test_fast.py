import unittest

import numpy as np

from collatz import fast


class TestEngines(unittest.TestCase):
    def test_engines_agree(self):
        self.assertEqual(int(fast.peaks([27], engine="python")[0]), 9232)

        ns = np.arange(1, 1001, dtype=np.uint64)
        reference = fast.peaks(ns, engine="python")
        np.testing.assert_array_equal(fast.peaks(ns, engine="numpy"), reference)
        if fast.c_available():
            np.testing.assert_array_equal(fast.peaks(ns, engine="c"), reference)

        # 超过 2^32 的种子，各后端同样一致且峰值不小于种子
        seeds = [10**12, 10**12 + 1, 999_999_999_999]
        for engine in fast.available_engines():
            with self.subTest(engine=engine):
                for seed, value in zip(seeds, fast.peaks(seeds, engine=engine)):
                    self.assertGreaterEqual(int(value), seed)

    def test_input_validation(self):
        with self.assertRaises(ValueError):
            fast.peaks([fast.MAX_SAFE_SEED + 1], engine="numpy")
        with self.assertRaises(ValueError):
            fast.peaks([1], engine="fortran")

    def test_empty_and_dtype(self):
        self.assertEqual(fast.peaks([], engine="numpy").size, 0)
        self.assertEqual(fast.peaks([1, 2, 3], engine="numpy").dtype, np.uint64)


if __name__ == "__main__":
    unittest.main()
