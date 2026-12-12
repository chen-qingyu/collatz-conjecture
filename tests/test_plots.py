import sys
import tempfile
import unittest
from pathlib import Path

from collatz import core, plots


class TestNiceNumbers(unittest.TestCase):
    def test_nice_numbers(self):
        for value, expected in {1: 1, 52: 60, 9232: 10000, 12345: 15000}.items():
            with self.subTest(value=value):
                self.assertEqual(plots.nice_upper(value), expected)
        self.assertEqual(plots.nice_ylim([3, 52, 9232]), (0, 10000))
        for values, expected in [([1], (1, 10)), ([52], (1, 100)), ([9232], (1, 10000))]:
            with self.subTest(values=values):
                self.assertEqual(plots.nice_log_ylim(values), expected)


class TestPlots(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_configure_picks_cjk_font(self):
        font = plots.configure()
        if sys.platform == "win32":
            self.assertIsNotNone(font)
        # 其他平台允许找不到中文字体，只要不抛异常

    def test_peaks_axes(self):
        ns = list(range(1, 51))
        peaks = [core.peak(n) for n in ns]
        self.assertEqual(plots.figure_peaks(ns, peaks).axes[0].get_ylim(), (0.0, 10000.0))
        self.assertEqual(plots.figure_peaks(ns, peaks, ylim=(0, 50_000)).axes[0].get_ylim(),
                         (0.0, 50_000.0))
        ax = plots.figure_peaks(ns, peaks, logy=True).axes[0]
        self.assertEqual((ax.get_yscale(), ax.get_ylim()), ("log", (1.0, 10_000.0)))
        ax = plots.figure_peaks(ns, peaks, logx=True, logy=True).axes[0]
        self.assertEqual((ax.get_xscale(), ax.get_xlim()), ("log", (1.0, 50.0)))
        # 小区间纵轴自动取到 60
        ns10 = list(range(1, 11))
        self.assertEqual(plots.figure_peaks(ns10, [core.peak(n) for n in ns10]).axes[0].get_ylim(),
                         (0.0, 60.0))

    def test_trajectory_axes(self):
        seq = core.trajectory(27)
        ax = plots.figure_trajectory(27, seq, logy=True).axes[0]
        self.assertEqual((ax.get_yscale(), ax.get_ylim()), ("log", (1.0, 10_000.0)))
        fig = plots.figure_trajectory(3, core.trajectory(3), ylim=(0, 100))
        self.assertEqual(fig.axes[0].get_ylim(), (0.0, 100.0))
        self.assertIn("n = 3", fig.axes[0].get_title())

    def test_save(self):
        plots.configure()
        seq = core.trajectory(3)
        png = plots.save(plots.figure_trajectory(3, seq), self.tmp / "no_suffix")
        self.assertEqual(png.suffix, ".png")          # 无后缀补 .png
        self.assertGreater(png.stat().st_size, 5_000)
        svg = plots.save(plots.figure_trajectory(3, seq), self.tmp / "fig.svg")
        self.assertEqual(svg.suffix, ".svg")
        self.assertTrue(svg.exists())

    def test_rejects_bad_input(self):
        ns = list(range(1, 51))
        peaks = [core.peak(n) for n in ns]
        with self.assertRaises(ValueError):
            plots.figure_peaks([1, 2, 3], [1, 2])       # 长度不一致
        with self.assertRaises(ValueError):
            plots.figure_peaks([], [])
        with self.assertRaises(ValueError):
            plots.figure_trajectory(1, [])
        with self.assertRaises(ValueError):
            plots.figure_peaks(ns, peaks, ylim=(0, 10_000), logy=True)   # 对数轴下限 0


if __name__ == "__main__":
    unittest.main()
