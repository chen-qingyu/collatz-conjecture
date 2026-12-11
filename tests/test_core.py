import unittest

from collatz import core


class TestMap(unittest.TestCase):
    def test_even_halves(self):
        self.assertEqual(core.T(4), 2)
        self.assertEqual(core.T(64), 32)

    def test_odd_maps_to_3n_plus_1(self):
        self.assertEqual(core.T(3), 10)
        self.assertEqual(core.T(27), 82)

    def test_rejects_non_positive(self):
        for n in (0, -1, -27):
            with self.assertRaises(ValueError):
                core.T(n)


class TestTrajectory(unittest.TestCase):
    def test_seed_1(self):
        self.assertEqual(core.trajectory(1), [1])

    def test_seed_27_shape(self):
        seq = core.trajectory(27)
        self.assertEqual(seq[0], 27)
        self.assertEqual(seq[-1], 1)
        self.assertEqual(len(seq) - 1, 111)       # a_111 = 1
        self.assertEqual(seq[10], 214)            # a_10

    def test_max_steps_limits_length(self):
        self.assertEqual(core.trajectory(27, max_steps=0), [27])
        seq = core.trajectory(27, max_steps=10)
        self.assertEqual(len(seq), 11)
        self.assertEqual(seq[-1], 214)

    def test_rejects_bad_arguments(self):
        with self.assertRaises(ValueError):
            core.trajectory(0)
        with self.assertRaises(ValueError):
            core.trajectory(27, max_steps=-1)


class TestPeak(unittest.TestCase):
    def test_small_values(self):
        self.assertEqual(core.peak(1), 1)
        self.assertEqual(core.peak(2), 2)
        self.assertEqual(core.peak(7), 52)

    def test_seed_27(self):
        self.assertEqual(core.peak(27), 9232)

    def test_peaks_up_to_50(self):
        peaks = {n: core.peak(n) for n in range(1, 51)}
        self.assertEqual(max(peaks.values()), 9232)
        tops = {n for n, v in peaks.items() if v == 9232}
        self.assertEqual(tops, {27, 31, 41, 47})


class TestStoppingTimes(unittest.TestCase):
    def test_total_stopping_time(self):
        expected = {1: 0, 2: 1, 3: 7, 6: 8, 7: 16, 9: 19, 27: 111}
        for n, steps in expected.items():
            with self.subTest(n=n):
                self.assertEqual(core.total_stopping_time(n), steps)

    def test_stopping_time(self):
        expected = {1: 0, 2: 1, 3: 6, 7: 11, 27: 96}
        for n, steps in expected.items():
            with self.subTest(n=n):
                self.assertEqual(core.stopping_time(n), steps)

    def test_stopping_time_matches_definition(self):
        for n in range(2, 500):
            seq = core.trajectory(n)
            k = core.stopping_time(n)
            self.assertLess(seq[k], n)
            self.assertTrue(all(v >= n for v in seq[:k]))


class TestParity(unittest.TestCase):
    def test_length_equals_total_stopping_time(self):
        for n in (2, 3, 7, 27, 97):
            self.assertEqual(len(core.parity_vector(n)), core.total_stopping_time(n))

    def test_values(self):
        self.assertEqual(core.parity_vector(1), [])
        self.assertEqual(core.parity_vector(2), [0])
        self.assertEqual(core.parity_vector(3), [1, 0, 1, 0, 0, 0, 0])

    def test_matches_trajectory(self):
        seq = core.trajectory(27)
        self.assertEqual(core.parity_vector(27), [v % 2 for v in seq[:-1]])


class TestSanity(unittest.TestCase):
    """经验验证：前一万个种子都落到 1（不是证明，只是冒烟测试）。"""

    def test_first_10000_reach_one(self):
        for n in range(1, 10_001):
            self.assertEqual(core.trajectory(n)[-1], 1, f"n = {n} 没有落到 1")


if __name__ == "__main__":
    unittest.main()
