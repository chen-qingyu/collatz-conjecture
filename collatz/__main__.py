"""命令行入口。

用法：
    python -m collatz stats 27                    # 打印 n = 27 的序列统计
    python -m collatz peaks --lo 1 --hi 50        # 图 1：n 区间的序列峰值
    python -m collatz trajectory 27               # 图 2：n = 27 的完整轨迹
    python -m collatz figures                     # 一次生成两图（默认参数）
"""

import argparse
from pathlib import Path

from . import core, plots

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FIG_DIR = ROOT / "figures"

DEFAULT_LO, DEFAULT_HI = 1, 50
DEFAULT_N = 27


def _positive_int(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"需要正整数，收到 {text!r}") from None
    if value < 1:
        raise argparse.ArgumentTypeError(f"需要正整数，收到 {value}")
    return value


def _ylim(text: str) -> tuple[float, float]:
    parts = text.replace(":", ",").split(",")
    try:
        lo, hi = (float(p) for p in parts)
    except ValueError:
        raise argparse.ArgumentTypeError("格式应为 MIN,MAX，例如 0,10000") from None
    if lo >= hi:
        raise argparse.ArgumentTypeError(f"下限 {lo} 必须小于上限 {hi}")
    return lo, hi


def _add_output_options(sp: argparse.ArgumentParser, *, out_help: str) -> None:
    sp.add_argument("--out", type=Path, default=None, help=out_help)
    sp.add_argument("--dpi", type=_positive_int, default=plots.DEFAULT_DPI,
                    help=f"输出分辨率（默认 {plots.DEFAULT_DPI}）")
    sp.add_argument("--ylim", type=_ylim, default=None, metavar="MIN,MAX",
                    help="纵轴范围，缺省按数据自动取整")
    sp.add_argument("--logy", action="store_true",
                    help="纵轴取对数（峰值跨数量级时更好看）")


def _resolve_out(out: Path | None, default: Path) -> Path:
    """--out 给目录时，用默认文件名写进该目录。"""
    if out is None:
        return default
    return out / default.name if out.is_dir() else out


def _scale_suffix(logx: bool, logy: bool) -> str:
    """文件名区分坐标类型：-logx / -logy / -loglog，线性版不加后缀。"""
    if logx and logy:
        return "-loglog"
    if logx:
        return "-logx"
    if logy:
        return "-logy"
    return ""


def _summary_peaks(ns: list[int], peaks: list[int]) -> None:
    top = max(peaks)
    tops = [n for n, v in zip(ns, peaks) if v == top]
    print(f"n = {ns[0]}~{ns[-1]} 共 {len(ns)} 个种子；最大峰值 {top}，出现于 n = {tops}")


def _summary_trajectory(n: int, seq: list[int]) -> None:
    top = max(seq)
    print(f"n = {n} 共 {len(seq) - 1} 次迭代；峰值 {top}（k = {seq.index(top)}）；"
          f"a_{len(seq) - 1} = {seq[-1]}")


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


def cmd_peaks(lo: int, hi: int, out: Path | None, dpi: int,
              ylim: tuple[float, float] | None, logx: bool, logy: bool) -> Path:
    ns = list(range(lo, hi + 1))
    peaks = [core.peak(n) for n in ns]
    fig = plots.figure_peaks(ns, peaks, ylim=ylim, logx=logx, logy=logy, dpi=dpi)
    path = plots.save(fig, _resolve_out(
        out, DEFAULT_FIG_DIR / f"fig1_peaks_{lo}-{hi}{_scale_suffix(logx, logy)}.png"))
    print("图 1 已输出：", path)
    _summary_peaks(ns, peaks)
    return path


def cmd_trajectory(n: int, out: Path | None, dpi: int,
                   ylim: tuple[float, float] | None, logy: bool) -> Path:
    seq = core.trajectory(n)
    fig = plots.figure_trajectory(n, seq, ylim=ylim, logy=logy, dpi=dpi)
    path = plots.save(fig, _resolve_out(
        out, DEFAULT_FIG_DIR / f"fig2_trajectory_{n}{_scale_suffix(False, logy)}.png"))
    print("图 2 已输出：", path)
    _summary_trajectory(n, seq)
    return path


def cmd_figures(lo: int, hi: int, n: int, out_dir: Path, dpi: int,
                ylim: tuple[float, float] | None, logy: bool) -> tuple[Path, Path]:
    ns = list(range(lo, hi + 1))
    peaks = [core.peak(n) for n in ns]
    seq = core.trajectory(n)
    # 两图共用同一纵轴高度，便于直接对照；显式 --ylim 优先
    if ylim is None:
        values = [max(peaks), max(seq)]
        ylim = plots.nice_log_ylim(values) if logy else plots.nice_ylim(values)
    paths = (
        plots.save(plots.figure_peaks(ns, peaks, ylim=ylim, logy=logy, dpi=dpi),
                   out_dir / f"fig1_peaks_{lo}-{hi}{_scale_suffix(False, logy)}.png"),
        plots.save(plots.figure_trajectory(n, seq, ylim=ylim, logy=logy, dpi=dpi),
                   out_dir / f"fig2_trajectory_{n}{_scale_suffix(False, logy)}.png"),
    )
    for path in paths:
        print("已输出：", path)
    _summary_peaks(ns, peaks)
    _summary_trajectory(n, seq)
    return paths


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m collatz", description="Collatz 3x+1 探索")
    sub = parser.add_subparsers(dest="cmd")

    st = sub.add_parser("stats", help="打印某个种子的序列统计")
    st.add_argument("n", type=_positive_int, nargs="?", default=DEFAULT_N)

    pk = sub.add_parser("peaks", help="生成图 1：n 区间的序列峰值折线图")
    pk.add_argument("--lo", type=_positive_int, default=DEFAULT_LO, help=f"起始种子（默认 {DEFAULT_LO}）")
    pk.add_argument("--hi", type=_positive_int, default=DEFAULT_HI, help=f"结束种子（默认 {DEFAULT_HI}）")
    _add_output_options(pk, out_help="输出文件（默认 figures/fig1_peaks_<lo>-<hi>[-logx|-logy|-loglog].png）")
    pk.add_argument("--logx", action="store_true",
                    help="横轴取对数；与 --logy 同开即双对数坐标")

    tr = sub.add_parser("trajectory", help="生成图 2：单个种子的完整轨迹")
    tr.add_argument("n", type=_positive_int, nargs="?", default=DEFAULT_N,
                    help=f"起始种子（默认 {DEFAULT_N}）")
    _add_output_options(tr, out_help="输出文件（默认 figures/fig2_trajectory_<n>.png）")

    fg = sub.add_parser("figures", help="一次生成图 1 和图 2")
    fg.add_argument("--lo", type=_positive_int, default=DEFAULT_LO, help=f"图 1 起始种子（默认 {DEFAULT_LO}）")
    fg.add_argument("--hi", type=_positive_int, default=DEFAULT_HI, help=f"图 1 结束种子（默认 {DEFAULT_HI}）")
    fg.add_argument("-n", "--n", type=_positive_int, default=DEFAULT_N,
                    help=f"图 2 的种子（默认 {DEFAULT_N}）")
    fg.add_argument("--out-dir", type=Path, default=DEFAULT_FIG_DIR, help="输出目录")
    fg.add_argument("--dpi", type=_positive_int, default=plots.DEFAULT_DPI,
                    help=f"输出分辨率（默认 {plots.DEFAULT_DPI}）")
    fg.add_argument("--ylim", type=_ylim, default=None, metavar="MIN,MAX",
                    help="纵轴范围，缺省按两图数据自动取整并共用")
    fg.add_argument("--logy", action="store_true",
                    help="两图统一用对数纵轴")

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.cmd == "peaks":
        if args.hi < args.lo:
            parser.error("--hi 不能小于 --lo")
        plots.configure()
        cmd_peaks(args.lo, args.hi, args.out, args.dpi, args.ylim, args.logx, args.logy)
    elif args.cmd == "trajectory":
        plots.configure()
        cmd_trajectory(args.n, args.out, args.dpi, args.ylim, args.logy)
    elif args.cmd == "figures":
        if args.hi < args.lo:
            parser.error("--hi 不能小于 --lo")
        plots.configure()
        cmd_figures(args.lo, args.hi, args.n, args.out_dir, args.dpi, args.ylim, args.logy)
    else:
        cmd_stats(getattr(args, "n", DEFAULT_N))


if __name__ == "__main__":
    main()
