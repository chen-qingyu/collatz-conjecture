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

    def test_records(self):
        text = self.run_cli("records", "--hi", "1000")
        self.assertIn("记录点（总停时", text)
        self.assertIn("A006877", text)
        self.assertIn("OEIS 对照", text)

        text = self.run_cli("records", "--hi", "1000", "--metric", "peak")
        self.assertIn("A006884", text)

        out = self.tmp / "records.csv"
        text = self.run_cli("records", "--hi", "100", "--metric", "stop", "--csv", str(out))
        self.assertTrue(out.exists())
        self.assertEqual(out.read_text(encoding="utf-8").splitlines()[0], "seed,value")
        self.assertIn("记录点已写入", text)

    def test_hist_and_stripes(self):
        text = self.run_cli("hist", "--hi", "500", "--out", str(self.tmp), "--dpi", "72")
        self.assertTrue((self.tmp / "fig3_stopping_total_500.png").exists())
        self.assertIn("图 3", text)
        self.assertIn("中位数", text)

        self.run_cli("hist", "--hi", "500", "--metric", "stop", "--out", str(self.tmp), "--dpi", "72")
        self.assertTrue((self.tmp / "fig3_stopping_stop_500.png").exists())

        text = self.run_cli("stripes", "--hi", "500", "--out", str(self.tmp), "--dpi", "72")
        self.assertTrue((self.tmp / "fig4_peaks_stripes_500.png").exists())
        self.assertIn("图 4", text)

    def test_hist_and_stripes_limits(self):
        for name, argv in (
            ("hist 超上限", ("hist", "--hi", "10e9")),
            ("stripes 超上限", ("stripes", "--hi", "10e9")),
        ):
            with self.subTest(name), self.assertRaises(SystemExit):
                self.run_cli(*argv)

    def test_accel(self):
        text = self.run_cli("accel", "27")
        self.assertIn("ν(3n+1)", text)
        self.assertIn("加速映射", text)
        self.assertIn("仿射形式", text)
        self.assertIn("加速轨迹步数", text)

        text = self.run_cli("accel", "27", "--full")
        self.assertIn("奇偶向量", text)
        self.assertIn("加速轨迹", text)

        text = self.run_cli("accel", "8")
        self.assertIn("只对奇数定义", text)

    def test_residues(self):
        text = self.run_cli("residues", "--hi", "500", "--bits", "8", "--out", str(self.tmp), "--dpi", "72")
        self.assertIn("Terras 同余性", text)
        self.assertIn("失败 0 个", text)
        self.assertIn("图 5", text)
        self.assertTrue((self.tmp / "fig5_residue_stopping_8.png").exists())
        with self.assertRaises(SystemExit):
            self.run_cli("residues", "--bits", "30")

    def test_random(self):
        text = self.run_cli("random", "--count", "5", "--digits", "6", "--seed", "1")
        self.assertIn("随机大数", text)
        self.assertIn("总停时", text)

        out = self.tmp / "random.csv"
        text = self.run_cli("random", "--count", "3", "--digits", "4", "--seed", "2", "--csv", str(out))
        self.assertTrue(out.exists())
        self.assertEqual(out.read_text(encoding="utf-8").splitlines()[0], "seed,steps,peak")
        self.assertIn("结果已写入", text)

        # 同一随机种子结果可复现
        first = self.run_cli("random", "--count", "3", "--digits", "6", "--seed", "4")
        second = self.run_cli("random", "--count", "3", "--digits", "6", "--seed", "4")
        self.assertEqual(first, second)
        with self.assertRaises(SystemExit):
            self.run_cli("random", "--digits", "19")

    def test_tree(self):
        text = self.run_cli("tree", "--limit", "200")
        self.assertIn("反树", text)
        self.assertIn("peak(n) ≤ limit", text)
        self.assertIn("True", text)

        out = self.tmp / "tree.csv"
        text = self.run_cli("tree", "--limit", "100", "--csv", str(out))
        self.assertTrue(out.exists())
        self.assertEqual(out.read_text(encoding="utf-8").splitlines()[0], "n,depth")
        self.assertIn("反树已写入", text)

    def test_qx(self):
        text = self.run_cli("qx", "13", "--q", "5")
        self.assertIn("q = 5", text)
        self.assertIn("循环，长度 10", text)

        text = self.run_cli("qx", "--q", "3", "--lo", "1", "--hi", "20")
        self.assertIn("进入循环 20 个", text)
        self.assertIn("循环长度分布：{3: 20}", text)

        out = self.tmp / "qx.csv"
        text = self.run_cli(
            "qx", "--q", "5", "--lo", "1", "--hi", "30", "--max-steps", "100", "--csv", str(out)
        )
        self.assertTrue(out.exists())
        self.assertEqual(out.read_text(encoding="utf-8").splitlines()[0], "n,outcome,cycle_length,peak,steps")
        self.assertIn("结果已写入", text)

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
