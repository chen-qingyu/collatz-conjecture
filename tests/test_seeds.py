import unittest

from collatz.cli import _choose_seeds


class TestChooseSeeds(unittest.TestCase):
    def test_without_sampling(self):
        self.assertEqual([int(s) for s in _choose_seeds(1, 5, None, logx=False)], [1, 2, 3, 4, 5])
        # 抽样数多于区间长度时去重，不留空洞
        self.assertEqual(sorted({int(s) for s in _choose_seeds(1, 3, 10, logx=False)}), [1, 2, 3])

    def test_sampling_spacing(self):
        log_seeds = _choose_seeds(1, 10**12, 1000, logx=True)
        self.assertEqual((int(log_seeds[0]), int(log_seeds[-1])), (1, 10**12))
        self.assertLessEqual(len(log_seeds), 1000)
        # 对数间隔：相邻比值大致恒定（取整/去重后允许少量抖动）
        ratios = log_seeds[1:].astype(float) / log_seeds[:-1].astype(float)
        self.assertLess(float(ratios.max()), 3.0)

        uni_seeds = _choose_seeds(1, 10**9, 100, logx=False)
        self.assertEqual((int(uni_seeds[0]), int(uni_seeds[-1])), (1, 10**9))
        # 对数间隔在低端起手更密：第二个点接近 1，均匀间隔则是 ~1e7
        self.assertLess(int(_choose_seeds(1, 10**9, 100, logx=True)[1]), int(uni_seeds[1]))
