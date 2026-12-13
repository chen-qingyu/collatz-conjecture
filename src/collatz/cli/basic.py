"""基础命令：单个种子的统计、区间峰值（图 1）、单条轨迹（图 2）。"""

from __future__ import annotations

import time
from typing import TYPE_CHECKING

import numpy as np

from collatz import core, fast, plots
from collatz.cli.base import (
    DEFAULT_FIG_DIR,
    DEFAULT_HI,
    DEFAULT_LO,
    DEFAULT_N,
    Command,
    add_output_options,
    format_seed,
    positive_int,
    require_lo_le_hi,
    require_min_samples,
    require_seed_budget,
    resolve_out,
    scale_suffix,
)

if TYPE_CHECKING:
    import argparse
    from pathlib import Path


def choose_seeds(lo: int, hi: int, samples: int | None, *, logx: bool) -> np.ndarray:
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


def _summary_peaks(ns: list[int], peaks: list[int]) -> None:
    top = max(peaks)
    tops = [n for n, v in zip(ns, peaks, strict=True) if v == top]
    print(f"n = {ns[0]:,}~{ns[-1]:,} 共 {len(ns):,} 个种子；最大峰值 {top:,}，出现于 n = {tops}")


def _summary_trajectory(n: int, seq: list[int]) -> None:
    top = max(seq)
    print(
        f"n = {n} 共 {len(seq) - 1} 次迭代；峰值 {top}（k = {seq.index(top)}）；a_{len(seq) - 1} = {seq[-1]}"
    )


def _stats(n: int) -> None:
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


def _peaks(
    lo: int,
    hi: int,
    out: Path | None,
    dpi: int,
    ylim: tuple[float, float] | None,
    *,
    logx: bool,
    logy: bool,
    samples: int | None,
) -> Path:
    seeds = choose_seeds(lo, hi, samples, logx=logx)
    ns = [int(n) for n in seeds]
    peaks, elapsed, engine = _compute_peaks(seeds)

    title = None
    if samples is not None:
        title = f"Collatz 猜想：n = {format_seed(lo)}~{format_seed(hi)} 的序列峰值（{len(ns):,} 个抽样）"
    fig = plots.figure_peaks(ns, peaks, ylim=ylim, logx=logx, logy=logy, dpi=dpi, title=title)

    sample_tag = f"-s{len(ns)}" if samples is not None else ""
    suffix = scale_suffix(logx=logx, logy=logy)
    default = DEFAULT_FIG_DIR / f"fig1_peaks_{lo}-{hi}{sample_tag}{suffix}.png"
    path = plots.save(fig, resolve_out(out, default))
    print("图 1 已输出：", path)
    print(f"计算 {len(ns):,} 个种子用时 {elapsed:.2f}s（{engine} 后端）")
    _summary_peaks(ns, peaks)
    return path


def _trajectory(n: int, out: Path | None, dpi: int, ylim: tuple[float, float] | None, *, logy: bool) -> Path:
    seq = core.trajectory(n)
    fig = plots.figure_trajectory(n, seq, ylim=ylim, logy=logy, dpi=dpi)
    path = plots.save(
        fig,
        resolve_out(out, DEFAULT_FIG_DIR / f"fig2_trajectory_{n}{scale_suffix(logx=False, logy=logy)}.png"),
    )
    print("图 2 已输出：", path)
    _summary_trajectory(n, seq)
    return path


def _add_stats(sp: argparse.ArgumentParser) -> None:
    sp.add_argument(
        "n", type=positive_int, nargs="?", default=DEFAULT_N, help=f"起始种子（默认 {DEFAULT_N}）"
    )


def _add_peaks(sp: argparse.ArgumentParser) -> None:
    sp.add_argument("--lo", type=positive_int, default=DEFAULT_LO, help=f"起始种子（默认 {DEFAULT_LO}）")
    sp.add_argument("--hi", type=positive_int, default=DEFAULT_HI, help=f"结束种子（默认 {DEFAULT_HI}）")
    add_output_options(
        sp,
        out_help="输出文件（默认 figures/fig1_peaks_<lo>-<hi>[-s<N>][-logx|-logy|-loglog].png）",
    )
    sp.add_argument("--logx", action="store_true", help="横轴取对数；与 --logy 同开即双对数坐标")
    sp.add_argument(
        "--samples",
        type=positive_int,
        default=None,
        metavar="N",
        help="只抽样 N 个种子（--logx 时按对数间隔，否则均匀间隔）",
    )


def _add_trajectory(sp: argparse.ArgumentParser) -> None:
    sp.add_argument(
        "n", type=positive_int, nargs="?", default=DEFAULT_N, help=f"起始种子（默认 {DEFAULT_N}）"
    )
    add_output_options(sp, out_help="输出文件（默认 figures/fig2_trajectory_<n>.png）")


def _run_stats(_parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    _stats(args.n)


def _run_peaks(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    require_lo_le_hi(parser, args.lo, args.hi)
    require_min_samples(parser, args.samples)
    count = args.hi - args.lo + 1
    points = args.samples if args.samples is not None else count
    require_seed_budget(parser, points, hint="请用 --samples N 抽样，例如 --samples 1000000")
    plots.configure()
    _peaks(
        args.lo,
        args.hi,
        args.out,
        args.dpi,
        args.ylim,
        logx=args.logx,
        logy=args.logy,
        samples=args.samples,
    )


def _run_trajectory(_parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    plots.configure()
    _trajectory(args.n, args.out, args.dpi, args.ylim, logy=args.logy)


COMMANDS = [
    Command("stats", "打印某个种子的序列统计", _add_stats, _run_stats),
    Command("peaks", "图 1：n 区间的序列峰值折线图", _add_peaks, _run_peaks),
    Command("trajectory", "图 2：单个种子的完整轨迹", _add_trajectory, _run_trajectory),
]
