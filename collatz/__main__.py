"""命令行入口。

用法：
    python -m collatz stats 27     # 打印 n = 27 的序列统计
    python -m collatz figures      # 生成图 1、图 2 到 figures/
    python -m collatz              # 等价于 stats 27
"""

import argparse
from pathlib import Path

from . import core, plots

ROOT = Path(__file__).resolve().parents[1]
N_PEAK_1_50 = 50


def cmd_stats(n: int) -> None:
    seq = core.trajectory(n)
    k_end = len(seq) - 1
    top = max(seq)
    k_top = seq.index(top)
    parity = core.parity_vector(n)[:16]

    print(f"n = {n}")
    print(f"  总停时（步数）      {k_end}")
    print(f"  峰值 max_k a_k      {top}（k = {k_top}）")
    print(f"  停时 σ(n)           {core.stopping_time(n)}")
    print(f"  末项 a_{k_end}          {seq[-1]}")
    print(f"  奇偶向量前 16 位    {' '.join(map(str, parity))}")


def cmd_figures(out_dir: Path) -> None:
    font = plots.configure()
    print(f"中文字体：{font or '未找到，使用默认字体'}")

    ns = list(range(1, N_PEAK_1_50 + 1))
    peaks = [core.peak(n) for n in ns]
    p1 = plots.save(plots.figure_peaks(ns, peaks), out_dir / "fig1_peaks_1-50.png")
    print("图 1 已输出：", p1)

    seq = core.trajectory(27)
    p2 = plots.save(plots.figure_trajectory(27, seq), out_dir / "fig2_trajectory_27.png")
    print("图 2 已输出：", p2)

    top = max(peaks)
    tops = [n for n, v in zip(ns, peaks) if v == top]
    print(f"n = 1~{N_PEAK_1_50} 最大峰值：{top}，出现于 n = {tops}")
    print(f"n = 27 全程：共 {len(seq) - 1} 次迭代，峰值 {max(seq)}"
          f"（k = {seq.index(max(seq))}），a_{len(seq) - 1} = {seq[-1]}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m collatz")
    sub = parser.add_subparsers(dest="cmd")

    st = sub.add_parser("stats", help="打印某个种子的序列统计")
    st.add_argument("n", type=int, nargs="?", default=27)

    fg = sub.add_parser("figures", help="生成图 1、图 2")
    fg.add_argument("--out", type=Path, default=ROOT / "figures", help="输出目录")

    args = parser.parse_args(argv)
    if args.cmd == "figures":
        cmd_figures(args.out)
    else:
        cmd_stats(getattr(args, "n", 27))


if __name__ == "__main__":
    main()
