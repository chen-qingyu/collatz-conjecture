"""命令行入口。

用法：
    uv run collatz stats 27                    # 打印 n = 27 的序列统计
    uv run collatz peaks --lo 1 --hi 50        # 图 1：n 区间的序列峰值
    uv run collatz trajectory 27               # 图 2：n = 27 的完整轨迹
    uv run collatz figures                     # 一次生成两图（默认参数）

大区间用 --samples 抽样，例如：
    uv run collatz peaks --lo 1 --hi 1e12 --samples 1000000 --logx --logy
"""

import argparse
import math
import time
from pathlib import Path

import numpy as np

from . import core, fast, plots

# 默认输出到当前目录下的 figures/：在仓库根目录运行时就是项目内的 figures/
DEFAULT_FIG_DIR = Path.cwd() / "figures"

DEFAULT_LO, DEFAULT_HI = 1, 50
DEFAULT_N = 27
# 抽样至少要两个点，否则连不成线
MIN_SAMPLES = 2

# 每个种子在内存里约占 160 B：种子数组 + 峰值数组 + 两个 Python list + 画图副本，
# 实测 1e7 个种子峰值约 1.7 GB。硬上限不设的话，--hi 1e13 会先被 np.arange 吃光内存，
# 所以超过这个数直接拒绝，只提示改用 --samples。
BYTES_PER_SEED = 160
MAX_SEEDS = 20_000_000


def _positive_int(text: str) -> int:
    """正整数，同时接受 1e12 这样的科学计数法写法。"""
    try:
        value = int(text)
    except ValueError:
        try:
            value = round(float(text))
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
    sp.add_argument(
        "--dpi", type=_positive_int, default=plots.DEFAULT_DPI, help=f"输出分辨率（默认 {plots.DEFAULT_DPI}）"
    )
    sp.add_argument(
        "--ylim", type=_ylim, default=None, metavar="MIN,MAX", help="纵轴范围，缺省按数据自动取整"
    )
    sp.add_argument("--logy", action="store_true", help="纵轴取对数（峰值跨数量级时更好看）")


def _resolve_out(out: Path | None, default: Path) -> Path:
    """--out 给目录时，用默认文件名写进该目录。"""
    if out is None:
        return default
    return out / default.name if out.is_dir() else out


def _scale_suffix(*, logx: bool, logy: bool) -> str:
    """文件名区分坐标类型：-logx / -logy / -loglog，线性版不加后缀。"""
    if logx and logy:
        return "-loglog"
    if logx:
        return "-logx"
    if logy:
        return "-logy"
    return ""


def _choose_seeds(lo: int, hi: int, samples: int | None, *, logx: bool) -> np.ndarray:
    """给出要计算的种子：不抽样时取整个区间，抽样时按坐标类型取点。

    抽样方式不再可配：``--logx`` 时用对数间隔（对数轴上间距均匀），
    否则用均匀间隔。
    """
    if samples is None:
        return np.arange(lo, hi + 1, dtype=np.uint64)
    values = np.geomspace(lo, hi, samples) if logx else np.linspace(lo, hi, samples)
    return np.unique(np.rint(values).astype(np.uint64))


def _compute_peaks(seeds: np.ndarray) -> tuple[list[int], float, str]:
    """算峰值，同时给出用了哪个后端（C > NumPy，与 fast.peaks 的默认一致）。"""
    engine = "c" if fast.c_available() else "numpy"
    t0 = time.perf_counter()
    values = fast.peaks(seeds)
    return [int(v) for v in values], time.perf_counter() - t0, engine


def _format_seed(n: int) -> str:
    """标题里的大整数用 10^k 或千分位，避免 1000000000000 这种长串。"""
    if n >= 10**6:
        exp = math.floor(math.log10(n))
        if 10**exp == n:
            return f"10^{exp}"
    return f"{n:,}"


def _summary_peaks(ns: list[int], peaks: list[int]) -> None:
    top = max(peaks)
    tops = [n for n, v in zip(ns, peaks, strict=True) if v == top]
    print(f"n = {ns[0]:,}~{ns[-1]:,} 共 {len(ns):,} 个种子；最大峰值 {top:,}，出现于 n = {tops}")


def _summary_trajectory(n: int, seq: list[int]) -> None:
    top = max(seq)
    print(
        f"n = {n} 共 {len(seq) - 1} 次迭代；峰值 {top}（k = {seq.index(top)}）；a_{len(seq) - 1} = {seq[-1]}"
    )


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


def cmd_peaks(
    lo: int,
    hi: int,
    out: Path | None,
    dpi: int,
    ylim: tuple[float, float] | None,
    *,
    logx: bool,
    logy: bool,
    samples: int | None = None,
) -> Path:
    seeds = _choose_seeds(lo, hi, samples, logx=logx)
    ns = [int(n) for n in seeds]
    peaks, elapsed, engine = _compute_peaks(seeds)

    title = None
    if samples is not None:
        title = f"Collatz 猜想：n = {_format_seed(lo)}~{_format_seed(hi)} 的序列峰值（{len(ns):,} 个抽样）"
    fig = plots.figure_peaks(ns, peaks, ylim=ylim, logx=logx, logy=logy, dpi=dpi, title=title)

    sample_tag = f"-s{len(ns)}" if samples is not None else ""
    suffix = _scale_suffix(logx=logx, logy=logy)
    default = DEFAULT_FIG_DIR / f"fig1_peaks_{lo}-{hi}{sample_tag}{suffix}.png"
    path = plots.save(fig, _resolve_out(out, default))
    print("图 1 已输出：", path)
    print(f"计算 {len(ns):,} 个种子用时 {elapsed:.2f}s（{engine} 后端）")
    _summary_peaks(ns, peaks)
    return path


def cmd_trajectory(
    n: int, out: Path | None, dpi: int, ylim: tuple[float, float] | None, *, logy: bool
) -> Path:
    seq = core.trajectory(n)
    fig = plots.figure_trajectory(n, seq, ylim=ylim, logy=logy, dpi=dpi)
    path = plots.save(
        fig,
        _resolve_out(out, DEFAULT_FIG_DIR / f"fig2_trajectory_{n}{_scale_suffix(logx=False, logy=logy)}.png"),
    )
    print("图 2 已输出：", path)
    _summary_trajectory(n, seq)
    return path


def cmd_figures(
    lo: int, hi: int, n: int, out_dir: Path, dpi: int, ylim: tuple[float, float] | None, *, logy: bool
) -> tuple[Path, Path]:
    seeds = np.arange(lo, hi + 1, dtype=np.uint64)
    peaks, elapsed, engine = _compute_peaks(seeds)
    ns = [int(v) for v in seeds]
    seq = core.trajectory(n)
    # 两图共用同一纵轴高度，便于直接对照；显式 --ylim 优先
    if ylim is None:
        values = [max(peaks), max(seq)]
        ylim = plots.nice_log_ylim(values) if logy else plots.nice_ylim(values)
    paths = (
        plots.save(
            plots.figure_peaks(ns, peaks, ylim=ylim, logy=logy, dpi=dpi),
            out_dir / f"fig1_peaks_{lo}-{hi}{_scale_suffix(logx=False, logy=logy)}.png",
        ),
        plots.save(
            plots.figure_trajectory(n, seq, ylim=ylim, logy=logy, dpi=dpi),
            out_dir / f"fig2_trajectory_{n}{_scale_suffix(logx=False, logy=logy)}.png",
        ),
    )
    for path in paths:
        print("已输出：", path)
    print(f"图 1 计算 {len(ns):,} 个种子用时 {elapsed:.2f}s（{engine} 后端）")
    _summary_peaks(ns, peaks)
    _summary_trajectory(n, seq)
    return paths


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="collatz", description="Collatz 3x+1 探索")
    sub = parser.add_subparsers(dest="cmd")

    st = sub.add_parser("stats", help="打印某个种子的序列统计")
    st.add_argument("n", type=_positive_int, nargs="?", default=DEFAULT_N)

    pk = sub.add_parser("peaks", help="生成图 1：n 区间的序列峰值折线图")
    pk.add_argument("--lo", type=_positive_int, default=DEFAULT_LO, help=f"起始种子（默认 {DEFAULT_LO}）")
    pk.add_argument("--hi", type=_positive_int, default=DEFAULT_HI, help=f"结束种子（默认 {DEFAULT_HI}）")
    _add_output_options(
        pk,
        out_help="输出文件（默认 figures/fig1_peaks_<lo>-<hi>[-s<N>][-logx|-logy|-loglog].png）",
    )
    pk.add_argument("--logx", action="store_true", help="横轴取对数；与 --logy 同开即双对数坐标")
    pk.add_argument(
        "--samples",
        type=_positive_int,
        default=None,
        metavar="N",
        help="只抽样 N 个种子（--logx 时按对数间隔，否则均匀间隔）",
    )

    tr = sub.add_parser("trajectory", help="生成图 2：单个种子的完整轨迹")
    tr.add_argument(
        "n", type=_positive_int, nargs="?", default=DEFAULT_N, help=f"起始种子（默认 {DEFAULT_N}）"
    )
    _add_output_options(tr, out_help="输出文件（默认 figures/fig2_trajectory_<n>.png）")

    fg = sub.add_parser("figures", help="一次生成图 1 和图 2")
    fg.add_argument(
        "--lo", type=_positive_int, default=DEFAULT_LO, help=f"图 1 起始种子（默认 {DEFAULT_LO}）"
    )
    fg.add_argument(
        "--hi", type=_positive_int, default=DEFAULT_HI, help=f"图 1 结束种子（默认 {DEFAULT_HI}）"
    )
    fg.add_argument(
        "-n", "--n", type=_positive_int, default=DEFAULT_N, help=f"图 2 的种子（默认 {DEFAULT_N}）"
    )
    fg.add_argument("--out-dir", type=Path, default=DEFAULT_FIG_DIR, help="输出目录")
    fg.add_argument(
        "--dpi", type=_positive_int, default=plots.DEFAULT_DPI, help=f"输出分辨率（默认 {plots.DEFAULT_DPI}）"
    )
    fg.add_argument(
        "--ylim", type=_ylim, default=None, metavar="MIN,MAX", help="纵轴范围，缺省按两图数据自动取整并共用"
    )
    fg.add_argument("--logy", action="store_true", help="两图统一用对数纵轴")

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.cmd == "peaks":
        if args.hi < args.lo:
            parser.error("--hi 不能小于 --lo")
        if args.samples is not None and args.samples < MIN_SAMPLES:
            parser.error(f"--samples 至少为 {MIN_SAMPLES}")
        count = args.hi - args.lo + 1
        points = args.samples if args.samples is not None else count
        if points > MAX_SEEDS:
            parser.error(
                f"一次最多算 {MAX_SEEDS:,} 个种子（约 {MAX_SEEDS * BYTES_PER_SEED / 2**30:.1f} GB），"
                f"当前要算 {points:,} 个；请用 --samples N 抽样，例如 --samples 1000000"
            )
        plots.configure()
        cmd_peaks(
            args.lo,
            args.hi,
            args.out,
            args.dpi,
            args.ylim,
            logx=args.logx,
            logy=args.logy,
            samples=args.samples,
        )
    elif args.cmd == "trajectory":
        plots.configure()
        cmd_trajectory(args.n, args.out, args.dpi, args.ylim, logy=args.logy)
    elif args.cmd == "figures":
        if args.hi < args.lo:
            parser.error("--hi 不能小于 --lo")
        if args.hi - args.lo + 1 > MAX_SEEDS:
            parser.error(
                f"一次最多算 {MAX_SEEDS:,} 个种子（约 {MAX_SEEDS * BYTES_PER_SEED / 2**30:.1f} GB），"
                f"当前区间有 {args.hi - args.lo + 1:,} 个；请收窄区间，"
                "或用 peaks --samples N 抽样出图"
            )
        plots.configure()
        cmd_figures(args.lo, args.hi, args.n, args.out_dir, args.dpi, args.ylim, logy=args.logy)
    else:
        cmd_stats(getattr(args, "n", DEFAULT_N))
