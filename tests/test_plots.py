import sys
import tempfile
import unittest
from pathlib import Path

from collatz import core, plots


class TestNiceNumbers(unittest.TestCase):
    def test_nice_upper(self):
        cases = {1: 1, 52: 60, 9232: 10000, 10000: 10000, 12345: 15000}
        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(plots.nice_upper(value), expected)

    def test_nice_ylim_starts_at_zero(self):
        self.assertEqual(plots.nice_ylim([3, 52, 9232]), (0, 10000))

    def test_nice_log_ylim(self):
        cases = [([1], (1, 10)), ([52], (1, 100)), ([9232], (1, 10000))]
        for values, expected in cases:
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

    def test_peaks_figure_saves(self):
        plots.configure()
        ns = list(range(1, 51))
        peaks = [core.peak(n) for n in ns]
        path = plots.save(plots.figure_peaks(ns, peaks), self.tmp / "fig1.png")
        self.assertTrue(path.exists())
        self.assertGreater(path.stat().st_size, 5_000)
        self.assertEqual(path.suffix, ".png")

    def test_auto_ylim_for_small_range(self):
        ns = list(range(1, 11))
        fig = plots.figure_peaks(ns, [core.peak(n) for n in ns])
        self.assertEqual(fig.axes[0].get_ylim(), (0.0, 60.0))

    def test_explicit_ylim_is_respected(self):
        ns = list(range(1, 51))
        fig = plots.figure_peaks(ns, [core.peak(n) for n in ns], ylim=(0, 50_000))
        self.assertEqual(fig.axes[0].get_ylim(), (0.0, 50_000.0))

    def test_logy_scale_for_peaks(self):
        ns = list(range(1, 51))
        fig = plots.figure_peaks(ns, [core.peak(n) for n in ns], logy=True)
        ax = fig.axes[0]
        self.assertEqual(ax.get_yscale(), "log")
        self.assertEqual(ax.get_ylim(), (1.0, 10_000.0))

    def test_logy_scale_for_trajectory(self):
        fig = plots.figure_trajectory(27, core.trajectory(27), logy=True)
        ax = fig.axes[0]
        self.assertEqual(ax.get_yscale(), "log")
        self.assertEqual(ax.get_ylim(), (1.0, 10_000.0))

    def test_loglog_scale(self):
        ns = list(range(1, 51))
        fig = plots.figure_peaks(ns, [core.peak(n) for n in ns], logx=True, logy=True)
        ax = fig.axes[0]
        self.assertEqual(ax.get_xscale(), "log")
        self.assertEqual(ax.get_yscale(), "log")
        self.assertEqual(ax.get_xlim(), (1.0, 50.0))

    def test_logy_rejects_zero_lower_bound(self):
        ns = list(range(1, 51))
        with self.assertRaises(ValueError):
            plots.figure_peaks(ns, [core.peak(n) for n in ns], ylim=(0, 10_000), logy=True)

    def test_trajectory_custom_seed_and_ylim(self):
        seq = core.trajectory(3)
        fig = plots.figure_trajectory(3, seq, ylim=(0, 100))
        self.assertEqual(fig.axes[0].get_ylim(), (0.0, 100.0))
        self.assertIn("n = 3", fig.axes[0].get_title())

    def test_trajectory_figure_saves(self):
        plots.configure()
        seq = core.trajectory(27)
        path = plots.save(plots.figure_trajectory(27, seq), self.tmp / "fig2.png")
        self.assertTrue(path.exists())
        self.assertGreater(path.stat().st_size, 5_000)

    def test_save_adds_png_suffix(self):
        plots.configure()
        seq = core.trajectory(3)
        path = plots.save(plots.figure_trajectory(3, seq), self.tmp / "no_suffix")
        self.assertEqual(path.suffix, ".png")
        self.assertTrue(path.exists())

    def test_save_honours_svg_format(self):
        plots.configure()
        seq = core.trajectory(3)
        path = plots.save(plots.figure_trajectory(3, seq), self.tmp / "fig.svg")
        self.assertEqual(path.suffix, ".svg")
        self.assertTrue(path.exists())

    def test_length_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            plots.figure_peaks([1, 2, 3], [1, 2])

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            plots.figure_peaks([], [])
        with self.assertRaises(ValueError):
            plots.figure_trajectory(1, [])


if __name__ == "__main__":
    unittest.main()
