import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from collatz.__main__ import main


class TestCli(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            main(list(argv))
        return out.getvalue()

    def test_stats(self):
        text = self.run_cli("stats", "3")
        self.assertIn("n = 3", text)
        self.assertIn("总停时（步数）", text)

    def test_peaks_custom_range(self):
        out = self.tmp / "peaks.png"
        text = self.run_cli("peaks", "--lo", "2", "--hi", "9", "--out", str(out), "--dpi", "72")
        self.assertTrue(out.exists())
        self.assertIn("n = 2~9", text)
        self.assertIn("最大峰值", text)

    def test_trajectory_custom_seed(self):
        out = self.tmp / "traj.png"
        text = self.run_cli("trajectory", "3", "--out", str(out), "--dpi", "72")
        self.assertTrue(out.exists())
        self.assertIn("n = 3", text)

    def test_figures_custom_parameters(self):
        text = self.run_cli("figures", "--lo", "1", "--hi", "5", "-n", "3",
                            "--out-dir", str(self.tmp), "--dpi", "72")
        self.assertTrue((self.tmp / "fig1_peaks_1-5.png").exists())
        self.assertTrue((self.tmp / "fig2_trajectory_3.png").exists())
        self.assertIn("n = 1~5", text)

    def test_out_may_be_a_directory(self):
        self.run_cli("peaks", "--lo", "1", "--hi", "5", "--out", str(self.tmp), "--dpi", "72")
        self.assertTrue((self.tmp / "fig1_peaks_1-5.png").exists())

    def test_shared_ylim_in_figures(self):
        self.run_cli("figures", "--lo", "1", "--hi", "5", "-n", "3",
                     "--out-dir", str(self.tmp), "--dpi", "72", "--ylim", "0,50000")
        self.assertTrue((self.tmp / "fig1_peaks_1-5.png").exists())

    def test_peaks_logy(self):
        out = self.tmp / "peaks_log.png"
        self.run_cli("peaks", "--lo", "1", "--hi", "50", "--logy",
                     "--out", str(out), "--dpi", "72")
        self.assertTrue(out.exists())

    def test_figures_logy(self):
        self.run_cli("figures", "--lo", "1", "--hi", "50", "--logy",
                     "--out-dir", str(self.tmp), "--dpi", "72")
        self.assertTrue((self.tmp / "fig1_peaks_1-50-logy.png").exists())
        self.assertTrue((self.tmp / "fig2_trajectory_27-logy.png").exists())
        self.assertFalse((self.tmp / "fig1_peaks_1-50.png").exists())

    def test_logy_default_name_has_suffix(self):
        self.run_cli("peaks", "--lo", "1", "--hi", "5", "--logy",
                     "--out", str(self.tmp), "--dpi", "72")
        self.assertTrue((self.tmp / "fig1_peaks_1-5-logy.png").exists())

    def test_logx_default_name_has_suffix(self):
        self.run_cli("peaks", "--lo", "1", "--hi", "50", "--logx",
                     "--out", str(self.tmp), "--dpi", "72")
        self.assertTrue((self.tmp / "fig1_peaks_1-50-logx.png").exists())

    def test_loglog_default_name_has_suffix(self):
        self.run_cli("peaks", "--lo", "1", "--hi", "500", "--logx", "--logy",
                     "--out", str(self.tmp), "--dpi", "72")
        self.assertTrue((self.tmp / "fig1_peaks_1-500-loglog.png").exists())

    def test_linear_default_name_unchanged(self):
        self.run_cli("trajectory", "3", "--out", str(self.tmp), "--dpi", "72")
        self.assertTrue((self.tmp / "fig2_trajectory_3.png").exists())

    def test_rejects_inverted_range(self):
        with self.assertRaises(SystemExit):
            self.run_cli("peaks", "--lo", "10", "--hi", "5")

    def test_rejects_bad_ylim(self):
        with self.assertRaises(SystemExit):
            self.run_cli("peaks", "--ylim", "1,0")

    def test_rejects_zero_seed(self):
        with self.assertRaises(SystemExit):
            self.run_cli("trajectory", "0")


if __name__ == "__main__":
    unittest.main()
