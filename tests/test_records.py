"""记录点与 OEIS 已知前缀的对照。

OEIS 数据只作为回归检查：能对上说明实现与公开数据一致，不构成任何证明。
"""

import unittest

import numpy as np

from collatz import core, fast, oeis


class TestRecordPoints(unittest.TestCase):
    def test_strictly_increasing_records(self):
        self.assertEqual(core.record_points([1, 3, 2, 5]), [(1, 1), (2, 3), (4, 5)])

    def test_ties_do_not_set_records(self):
        self.assertEqual(core.record_points([2, 2, 3, 3]), [(1, 2), (3, 3)])

    def test_start_offset_and_empty(self):
        self.assertEqual(core.record_points([], start=7), [])
        self.assertEqual(core.record_points([4, 9], start=7), [(7, 4), (8, 9)])


class TestVectorizedMetrics(unittest.TestCase):
    N = 300

    def test_total_stopping_times_match_core(self):
        ns = list(range(1, self.N + 1))
        self.assertEqual(
            [int(v) for v in fast.total_stopping_times(ns)],
            [core.total_stopping_time(n) for n in ns],
        )

    def test_stopping_times_match_core(self):
        ns = list(range(1, self.N + 1))
        self.assertEqual(
            [int(v) for v in fast.stopping_times(ns)],
            [core.stopping_time(n) for n in ns],
        )

    def test_empty(self):
        self.assertEqual(fast.total_stopping_times([]).size, 0)
        self.assertEqual(fast.stopping_times([]).size, 0)


class TestOeisRecords(unittest.TestCase):
    """n ≤ 100000 的记录点应与 OEIS 前缀完全一致。"""

    LIMIT = 100_000

    @classmethod
    def setUpClass(cls):
        seeds = np.arange(1, cls.LIMIT + 1, dtype=np.uint64)
        cls.points = {
            "total": core.record_points([int(v) for v in fast.total_stopping_times(seeds)]),
            "peak": core.record_points([int(v) for v in fast.peaks(seeds)]),
            "stop": core.record_points([int(v) for v in fast.stopping_times(seeds)]),
        }

    def known(self, metric):
        seeds = [s for s in oeis.SEEDS[metric] if s <= self.LIMIT]
        return seeds, oeis.VALUES[metric][: len(seeds)]

    def test_seeds_match(self):
        for metric in ("total", "peak", "stop"):
            with self.subTest(metric=metric):
                seeds, _ = self.known(metric)
                self.assertEqual([n for n, _ in self.points[metric]], seeds)

    def test_values_match(self):
        for metric in ("total", "peak", "stop"):
            with self.subTest(metric=metric):
                _, values = self.known(metric)
                self.assertEqual([v for _, v in self.points[metric]], values)

    def test_ids_are_documented(self):
        self.assertEqual(oeis.IDS["total"], ("A006877", "A006878"))
        self.assertEqual(oeis.IDS["peak"], ("A006884", "A006885"))
        self.assertEqual(oeis.IDS["stop"], ("A060412", "A217934"))
