import unittest

from collatz import core


class TestCore(unittest.TestCase):
    def test_map(self):
        # 偶数减半、奇数 3n+1，以及非法种子
        self.assertEqual([core.T(n) for n in (4, 64, 3, 27)], [2, 32, 10, 82])
        for n in (0, -1, -27):
            with self.subTest(n=n), self.assertRaises(ValueError):
                core.T(n)

    def test_trajectory_known_values(self):
        self.assertEqual(core.trajectory(1), [1])
        seq = core.trajectory(27)
        self.assertEqual((seq[0], seq[10], seq[-1]), (27, 214, 1))  # a_0 / a_10 / a_111
        self.assertEqual(len(seq) - 1, 111)

    def test_trajectory_max_steps(self):
        self.assertEqual(core.trajectory(27, max_steps=0), [27])
        seq = core.trajectory(27, max_steps=10)
        self.assertEqual((len(seq), seq[-1]), (11, 214))

    def test_trajectory_rejects_bad_arguments(self):
        with self.assertRaises(ValueError):
            core.trajectory(0)
        with self.assertRaises(ValueError):
            core.trajectory(27, max_steps=-1)

    def test_peak(self):
        self.assertEqual([core.peak(n) for n in (1, 2, 7, 27)], [1, 2, 52, 9232])
        peaks = {n: core.peak(n) for n in range(1, 51)}
        self.assertEqual(max(peaks.values()), 9232)
        # 9232 是 1~50 里的已知峰值，提成常量反而看不出指的是哪个数
        self.assertEqual(
            {n for n, v in peaks.items() if v == 9232},  # noqa: PLR2004
            {27, 31, 41, 47},
        )

    def test_stopping_times(self):
        total = {1: 0, 2: 1, 3: 7, 6: 8, 7: 16, 9: 19, 27: 111}
        stop = {1: 0, 2: 1, 3: 6, 7: 11, 27: 96}
        for n, steps in total.items():
            with self.subTest(kind="total", n=n):
                self.assertEqual(core.total_stopping_time(n), steps)
        for n, steps in stop.items():
            with self.subTest(kind="stop", n=n):
                self.assertEqual(core.stopping_time(n), steps)

    def test_stopping_time_matches_definition(self):
        # 停时定义：首次落到 n 以下的步数，此前各项都不小于 n
        for n in range(2, 300):
            seq = core.trajectory(n)
            k = core.stopping_time(n)
            self.assertLess(seq[k], n)
            self.assertTrue(all(v >= n for v in seq[:k]))

    def test_parity(self):
        self.assertEqual(core.parity_vector(1), [])
        self.assertEqual(core.parity_vector(3), [1, 0, 1, 0, 0, 0, 0])
        for n in (2, 7, 27, 97):
            with self.subTest(n=n):
                seq = core.trajectory(n)
                self.assertEqual(core.parity_vector(n), [v % 2 for v in seq[:-1]])


class TestSanity(unittest.TestCase):
    """经验验证：前一千个种子都落到 1（不是证明，只是冒烟测试）。"""

    def test_first_1000_reach_one(self):
        for n in range(1, 1001):
            self.assertEqual(core.trajectory(n)[-1], 1, f"n = {n} 没有落到 1")
