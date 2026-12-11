import sys
import tempfile
import unittest
from pathlib import Path

from collatz import core, plots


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

    def test_trajectory_figure_saves(self):
        plots.configure()
        seq = core.trajectory(27)
        path = plots.save(plots.figure_trajectory(27, seq), self.tmp / "fig2.png")
        self.assertTrue(path.exists())
        self.assertGreater(path.stat().st_size, 5_000)

    def test_length_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            plots.figure_peaks([1, 2, 3], [1, 2])


if __name__ == "__main__":
    unittest.main()
