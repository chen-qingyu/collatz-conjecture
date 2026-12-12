import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from collatz.cli import main


class TestCli(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def run_cli(self, *argv):
        return self.run_cli_both(*argv)[0]

    def run_cli_both(self, *argv):
        """返回 (stdout, stderr)，后者用来检查有没有意外输出。"""
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            main(list(argv))
        return out.getvalue(), err.getvalue()

    def test_stats(self):
        text = self.run_cli("stats", "3")
        self.assertIn("n = 3", text)
        self.assertIn("总停时（步数）", text)

    def test_peaks_names(self):
        # --out 给目录时按默认文件名写；坐标类型与抽样数体现在后缀里，互不覆盖
        cases = [
            (("--lo", "1", "--hi", "50"), "fig1_peaks_1-50.png"),
            (("--lo", "1", "--hi", "50", "--logy"), "fig1_peaks_1-50-logy.png"),
            (("--lo", "1", "--hi", "50", "--logx"), "fig1_peaks_1-50-logx.png"),
            (("--lo", "1", "--hi", "50", "--logx", "--logy"), "fig1_peaks_1-50-loglog.png"),
            (("--lo", "1", "--hi", "1000", "--samples", "100"), "fig1_peaks_1-1000-s100.png"),
        ]
        for args, name in cases:
            with self.subTest(name=name):
                self.run_cli("peaks", *args, "--out", str(self.tmp), "--dpi", "72")
                self.assertTrue((self.tmp / name).exists())

        out = self.tmp / "peaks.png"
        text = self.run_cli("peaks", "--lo", "2", "--hi", "9", "--out", str(out), "--dpi", "72")
        self.assertTrue(out.exists())
        self.assertIn("n = 2~9", text)
        self.assertIn("最大峰值", text)

    def test_trajectory(self):
        self.run_cli("trajectory", "3", "--out", str(self.tmp), "--dpi", "72")
        self.assertTrue((self.tmp / "fig2_trajectory_3.png").exists())
        out = self.tmp / "traj.png"
        text = self.run_cli("trajectory", "3", "--out", str(out), "--dpi", "72")
        self.assertTrue(out.exists())
        self.assertIn("n = 3", text)

    def test_figures(self):
        self.run_cli(
            "figures", "--lo", "1", "--hi", "5", "-n", "3", "--out-dir", str(self.tmp), "--dpi", "72"
        )
        self.assertTrue((self.tmp / "fig1_peaks_1-5.png").exists())
        self.assertTrue((self.tmp / "fig2_trajectory_3.png").exists())

        # 对数纵轴有独立文件名，不会覆盖线性版
        self.run_cli(
            "figures", "--lo", "1", "--hi", "50", "--logy", "--out-dir", str(self.tmp), "--dpi", "72"
        )
        self.assertTrue((self.tmp / "fig1_peaks_1-50-logy.png").exists())
        self.assertFalse((self.tmp / "fig1_peaks_1-50.png").exists())

        text = self.run_cli(
            "figures",
            "--lo",
            "1",
            "--hi",
            "50",
            "-n",
            "27",
            "--ylim",
            "0,50000",
            "--out-dir",
            str(self.tmp),
            "--dpi",
            "72",
        )
        self.assertIn("n = 1~50", text)
        self.assertIn("最大峰值", text)

    def test_sampled_large_range(self):
        self.run_cli(
            "peaks",
            "--lo",
            "1",
            "--hi",
            "1e12",
            "--samples",
            "50",
            "--logx",
            "--logy",
            "--out",
            str(self.tmp),
            "--dpi",
            "72",
        )
        self.assertEqual(len(list(self.tmp.glob("*.png"))), 1)

    def test_limits(self):
        # 超过 2000 万的点数在分配内存前就拒绝
        cases = [
            ("大区间", ("peaks", "--lo", "1", "--hi", "1e13")),
            ("超大抽样数", ("peaks", "--lo", "1", "--hi", "10", "--samples", "100000000")),
            ("figures 大区间", ("figures", "--lo", "1", "--hi", "1e13", "--out-dir", str(self.tmp))),
        ]
        err = io.StringIO()
        for name, argv in cases:
            with self.subTest(name), self.assertRaises(SystemExit), contextlib.redirect_stderr(err):
                main(list(argv))
        self.assertIn("--samples", err.getvalue())

    def test_removed_options_are_rejected(self):
        for option, value in (("--sample-mode", "log"), ("--engine", "numpy")):
            with self.subTest(option=option), self.assertRaises(SystemExit):
                self.run_cli("peaks", "--lo", "1", "--hi", "5", option, value)

    def test_rejects_bad_arguments(self):
        cases = [
            ("倒区间", ("peaks", "--lo", "10", "--hi", "5")),
            ("坏 ylim", ("peaks", "--ylim", "1,0")),
            ("零种子", ("trajectory", "0")),
        ]
        for name, argv in cases:
            with self.subTest(name), self.assertRaises(SystemExit):
                self.run_cli(*argv)

    def test_no_stderr_noise(self):
        # 不抽样也直接算，不再打印大区间警告
        out = self.tmp / "quiet.png"
        text, err = self.run_cli_both("peaks", "--lo", "1", "--hi", "20", "--out", str(out), "--dpi", "72")
        self.assertEqual(err, "")
        self.assertTrue(out.exists())
        self.assertIn("n = 1~20", text)
