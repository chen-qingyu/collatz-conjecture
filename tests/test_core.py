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

    def test_two_adic_val(self):
        self.assertEqual([core.two_adic_val(n) for n in (0, 1, 2, 8, 12)], [0, 0, 1, 3, 2])
        with self.assertRaises(ValueError):
            core.two_adic_val(-5)

    def test_accelerate(self):
        self.assertEqual([core.accelerate(n) for n in (1, 3, 27)], [1, 5, 41])
        with self.assertRaises(ValueError):
            core.accelerate(4)
        # 加速映射把奇数映到奇数
        self.assertTrue(all(core.accelerate(n) % 2 == 1 for n in range(1, 500, 2)))

    def test_accelerated_trajectory(self):
        seq = core.accelerated_trajectory(27)
        self.assertEqual((seq[0], seq[-1]), (27, 1))
        self.assertEqual(len(seq) - 1, core.parity_stats(27)[0])  # 步数 = 奇数步数
        self.assertTrue(all(x % 2 == 1 for x in seq))
        for n in (1, 3, 7, 97):
            with self.subTest(n=n):
                self.assertEqual(core.accelerated_trajectory(n)[-1], 1)
        with self.assertRaises(ValueError):
            core.accelerated_trajectory(2)

    def test_parity_stats(self):
        self.assertEqual(core.parity_stats(3), (2, 5, 4))
        for n in (3, 7, 27, 97):
            with self.subTest(n=n):
                odd, even, longest = core.parity_stats(n)
                vector = core.parity_vector(n)
                self.assertEqual((odd, even), (vector.count(1), vector.count(0)))
                self.assertEqual(odd + even, core.total_stopping_time(n))
                self.assertLessEqual(longest, even)

    def test_affine_state(self):
        # 与 Lean 层 affState 27 5 的结果一致
        self.assertEqual(core.affine_state(27, 5), (2, 5, 3))
        for n in (5, 7, 27, 97):
            for k in range(12):
                with self.subTest(n=n, k=k):
                    a, b, den = core.affine_state(n, k)
                    self.assertEqual(core.iterate(n, k) * 2**den, 3**a * n + b)
        with self.assertRaises(ValueError):
            core.affine_state(5, -1)

    def test_residue_stopping_times(self):
        table = core.residue_stopping_times(3)
        self.assertEqual(set(table), {1, 3, 5, 7})
        for r, d in table.items():
            self.assertEqual(d, core.stopping_time(r + 8))
        with self.assertRaises(ValueError):
            core.residue_stopping_times(0)

    def test_terras_congruence(self):
        # 数值验证：hi 以内不应出现反例
        self.assertEqual(core.terras_failures(3000), [])
        with self.assertRaises(ValueError):
            core.terras_failures(100, shifts=0)

    def test_reverse_preimages(self):
        self.assertEqual(core.reverse_preimages(1), [2])
        self.assertEqual(core.reverse_preimages(2), [4])
        self.assertEqual(core.reverse_preimages(4), [8, 1])
        self.assertEqual(core.reverse_preimages(10), [20, 3])
        # 每个逆像 n 都满足 T(n) = m
        for m in range(1, 200):
            for n in core.reverse_preimages(m):
                self.assertEqual(core.T(n), m)

    def test_reverse_tree(self):
        self.assertEqual(core.reverse_tree(10), {1: 0, 2: 1, 4: 2, 8: 3})
        for limit in (200, 1000):
            with self.subTest(limit=limit):
                tree = core.reverse_tree(limit)
                expected = {n for n in range(1, limit + 1) if core.peak(n) <= limit}
                self.assertEqual(set(tree), expected)
                for n, depth in tree.items():
                    self.assertEqual(depth, core.total_stopping_time(n))

    def test_qx_map(self):
        self.assertEqual(core.qx_map(13, 5), 66)
        self.assertEqual(core.qx_map(66, 5), 33)
        self.assertEqual(core.qx_map(4, 3), 2)
        with self.assertRaises(ValueError):
            core.qx_map(5, 0)

    def test_qx_trajectory(self):
        # q = 5 的 10-循环：13 → 66 → … → 26 → 13
        seq, cycle_start = core.qx_trajectory(13, 5)
        self.assertEqual((cycle_start, len(seq), seq[-1]), (0, 10, 26))
        # q = 3 就是原版：1 → 4 → 2 → 1
        seq, cycle_start = core.qx_trajectory(1, 3)
        self.assertEqual((cycle_start, len(seq)), (0, 3))
        # q = 7 的 3 号种子在 50 步内不回来（疑似发散）
        _, cycle_start = core.qx_trajectory(3, 7, max_steps=50)
        self.assertIsNone(cycle_start)
        with self.assertRaises(ValueError):
            core.qx_trajectory(5, 3, max_steps=-1)


class TestSanity(unittest.TestCase):
    """经验验证：前一千个种子都落到 1（不是证明，只是冒烟测试）。"""

    def test_first_1000_reach_one(self):
        for n in range(1, 1001):
            self.assertEqual(core.trajectory(n)[-1], 1, f"n = {n} 没有落到 1")
