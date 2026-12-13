"""区间统计与图表命令：记录点、停时分布（图 3）、Collatz 条纹（图 4）、残类统计（图 5）。"""

from __future__ import annotations

import time
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from collatz import core, fast, oeis, plots
from collatz.cli.base import (
    DEFAULT_FIG_DIR,
    Command,
    add_file_output,
    bounded_int,
    positive_int,
    require_seed_budget,
    resolve_out,
)

if TYPE_CHECKING:
    import argparse

# 残类统计里 2^k 的上限：k = 22 时已有 2^21 个奇残类，再大只是慢慢等
MAX_RESIDUE_BITS = 22


def _records(hi: int, metric: str, csv_path: Path | None) -> None:
    """扫描 1~hi，打印某一指标（总停时 / 峰值 / 停时）的记录点，并与 OEIS 对照。"""
    seeds = np.arange(1, hi + 1, dtype=np.uint64)
    t0 = time.perf_counter()
    if metric == "peak":
        values = fast.peaks(seeds)
    elif metric == "total":
        values = fast.total_stopping_times(seeds)
    else:
        values = fast.stopping_times(seeds)
    elapsed = time.perf_counter() - t0
    points = core.record_points([int(v) for v in values])

    label = oeis.LABELS[metric]
    seed_id, value_id = oeis.IDS[metric]
    print(f"记录点（{label}，n ≤ {hi:,}）：共 {len(points)} 个，用时 {elapsed:.2f}s")
    print(f"{'n':>12}  {label:>10}")
    for n, value in points:
        print(f"{n:>12,}  {value:>10,}")

    known_seeds = [s for s in oeis.SEEDS[metric] if s <= hi]
    known_values = oeis.VALUES[metric][: len(known_seeds)]
    n_seed = oeis.prefix_matches([n for n, _ in points], known_seeds)
    n_value = oeis.prefix_matches([v for _, v in points], known_values)
    print(
        f"OEIS 对照：{seed_id} 前 {n_seed}/{len(known_seeds)} 项一致，"
        f"{value_id} 前 {n_value}/{len(known_values)} 项一致"
    )
    if n_seed < min(len(points), len(known_seeds)):
        print(
            f"  第 {n_seed + 1} 个记录点起不一致：本程序 {points[n_seed][0]:,}，OEIS {known_seeds[n_seed]:,}"
        )

    if csv_path is not None:
        csv_path.write_text(
            "seed,value\n" + "".join(f"{n},{value}\n" for n, value in points), encoding="utf-8"
        )
        print("记录点已写入：", csv_path)


def _hist(hi: int, metric: str, out: Path | None, dpi: int) -> Path:
    """图 3：扫描 1~hi 的停时，画分布直方图。"""
    seeds = np.arange(1, hi + 1, dtype=np.uint64)
    t0 = time.perf_counter()
    values = fast.total_stopping_times(seeds) if metric == "total" else fast.stopping_times(seeds)
    elapsed = time.perf_counter() - t0
    label = oeis.LABELS[metric]
    path = plots.save(
        plots.figure_stopping_hist(values, label=label, dpi=dpi),
        resolve_out(out, DEFAULT_FIG_DIR / f"fig3_stopping_{metric}_{hi}.png"),
    )
    print("图 3 已输出：", path)
    print(f"计算 {hi:,} 个种子用时 {elapsed:.2f}s")
    print(
        f"{label}：最小 {int(values.min()):,}，中位数 {int(np.median(values)):,}，最大 {int(values.max()):,}"
    )
    return path


def _stripes(hi: int, out: Path | None, dpi: int) -> Path:
    """图 4：扫描 1~hi 的峰值，画成二维密度热图（Collatz 条纹）。"""
    seeds = np.arange(1, hi + 1, dtype=np.uint64)
    t0 = time.perf_counter()
    values = fast.peaks(seeds)
    elapsed = time.perf_counter() - t0
    path = plots.save(
        plots.figure_stripes(seeds, values, dpi=dpi),
        resolve_out(out, DEFAULT_FIG_DIR / f"fig4_peaks_stripes_{hi}.png"),
    )
    print("图 4 已输出：", path)
    print(f"计算 {hi:,} 个种子用时 {elapsed:.2f}s；峰值范围 {int(values.min()):,}~{int(values.max()):,}")
    return path


def _residues(hi: int, bits: int, out: Path | None, dpi: int) -> Path:
    """残类 mod 2^k 的停时统计：Terras 同余性验证 + 分布图（图 5）。"""
    t0 = time.perf_counter()
    failures = core.terras_failures(hi)
    elapsed = time.perf_counter() - t0
    odds = len(range(3, hi + 1, 2))
    print(
        f"Terras 同余性（普通 T）：奇数 n ≤ {hi:,}（共 {odds:,} 个），"
        f"a(n) = d 时 a(n + t·2^d) = d（t = 1~3），失败 {len(failures)} 个，用时 {elapsed:.2f}s"
    )
    if failures:
        print("  首个反例：", failures[0])

    ks = [k for k in sorted({4, 8, 12, 16, 20, bits}) if k <= bits]
    print("mod 2^k 奇残类停时：")
    print(f"  {'k':>3}  {'奇残类数':>10}  {'均值':>7}  {'最大':>5}  {'a ≤ k 占比':>10}")
    series: list[tuple[int, np.ndarray]] = []
    for k in ks:
        residues = np.arange(1, 1 << k, 2, dtype=np.uint64) + np.uint64(1 << k)
        values = fast.stopping_times(residues)
        series.append((k, values))
        print(
            f"  {k:>3}  {len(residues):>10,}  {float(values.mean()):>7.2f}  "
            f"{int(values.max()):>5}  {float((values <= k).mean()):>10.3f}"
        )

    path = plots.save(
        plots.figure_residue_dist(series, max_stop=45, dpi=dpi),
        resolve_out(out, DEFAULT_FIG_DIR / f"fig5_residue_stopping_{ks[-1]}.png"),
    )
    print("图 5 已输出：", path)
    return path


def _add_records(sp: argparse.ArgumentParser) -> None:
    sp.add_argument("--hi", type=positive_int, default=1_000_000, help="扫描 1~HI 的种子（默认 1,000,000）")
    sp.add_argument(
        "--metric", choices=("total", "peak", "stop"), default="total", help="记录指标（默认 total）"
    )
    sp.add_argument("--csv", type=Path, default=None, help="把记录点写成 CSV（seed,value）")


def _add_hist(sp: argparse.ArgumentParser) -> None:
    sp.add_argument("--hi", type=positive_int, default=1_000_000, help="扫描 1~HI 的种子（默认 1,000,000）")
    sp.add_argument("--metric", choices=("total", "stop"), default="total", help="停时指标（默认 total）")
    add_file_output(sp, out_help="输出文件（默认 figures/fig3_stopping_<metric>_<hi>.png）")


def _add_stripes(sp: argparse.ArgumentParser) -> None:
    sp.add_argument("--hi", type=positive_int, default=1_000_000, help="扫描 1~HI 的种子（默认 1,000,000）")
    add_file_output(sp, out_help="输出文件（默认 figures/fig4_peaks_stripes_<hi>.png）")


def _add_residues(sp: argparse.ArgumentParser) -> None:
    sp.add_argument("--hi", type=positive_int, default=20_000, help="Terras 检查的奇数上界（默认 20,000）")
    sp.add_argument(
        "--bits",
        type=bounded_int(maximum=MAX_RESIDUE_BITS, label="--bits"),
        default=20,
        help=f"最大模数 2^k 的 k（默认 20，最多 {MAX_RESIDUE_BITS}）",
    )
    add_file_output(sp, out_help="输出文件（默认 figures/fig5_residue_stopping_<k>.png）")


def _run_records(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    require_seed_budget(parser, args.hi, hint="记录点需要连续扫描，请降低 --hi")
    _records(args.hi, args.metric, args.csv)


def _run_hist(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    require_seed_budget(parser, args.hi, hint="直方图需要连续扫描，请降低 --hi")
    plots.configure()
    _hist(args.hi, args.metric, args.out, args.dpi)


def _run_stripes(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    require_seed_budget(parser, args.hi, hint="热图需要连续扫描，请降低 --hi")
    plots.configure()
    _stripes(args.hi, args.out, args.dpi)


def _run_residues(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    require_seed_budget(parser, args.hi, hint="残类统计需要连续扫描，请降低 --hi")
    plots.configure()
    _residues(args.hi, args.bits, args.out, args.dpi)


COMMANDS = [
    Command("records", "打印记录点（总停时 / 峰值 / 停时）并与 OEIS 对照", _add_records, _run_records),
    Command("hist", "图 3：停时分布直方图", _add_hist, _run_hist),
    Command("stripes", "图 4：序列峰值热图（Collatz 条纹）", _add_stripes, _run_stripes),
    Command("residues", "残类 mod 2^k 的停时统计（Terras 同余性 + 图 5）", _add_residues, _run_residues),
]
