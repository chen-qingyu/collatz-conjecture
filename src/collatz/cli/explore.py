"""探索类命令：加速映射、随机大数、反树、qx+1 变体。"""

from __future__ import annotations

import random
import time
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np

from collatz import core, fast
from collatz.cli.base import (
    DEFAULT_N,
    Command,
    bounded_int,
    positive_int,
    require_lo_le_hi,
    require_seed_budget,
)

if TYPE_CHECKING:
    import argparse

# 随机大数最多 18 位十进制：再大就超出 uint64 安全区（fast 后端上限 1e18）
MAX_RANDOM_DIGITS = 18

# 单种子详情里轨迹最多打印多少项
MAX_TRAJECTORY_PRINT = 40

# 反树打印前多少层的节点数
TREE_LEVELS = 8


def _accel(n: int, *, full: bool) -> None:
    """加速映射与奇偶向量分析：奇数步数、ν、加速轨迹与仿射形式。"""
    odd, even, longest = core.parity_stats(n)
    total = odd + even
    print(f"n = {n}")
    print(f"  总停时              {total}（奇数步 {odd} + 偶数步 {even}）")
    print(f"  最长连续折半         {longest}")
    if n % 2:
        print(f"  ν(3n+1)             {core.two_adic_val(3 * n + 1)}")
        print(f"  加速映射            {n} → {core.accelerate(n)}")
        acc = core.accelerated_trajectory(n)
        print(f"  加速轨迹步数         {len(acc) - 1}（= 奇数步数 {odd}）")
        if full:
            print("  加速轨迹            " + " → ".join(str(x) for x in acc))
    else:
        print("  加速映射            只对奇数定义（n 为偶数）")

    steps = min(total, 8)
    a, b, den = core.affine_state(n, steps)
    print(f"  仿射形式（前 {steps} 步）  a_{steps} · 2^{den} = 3^{a} · n + {b}")
    if full:
        print("  奇偶向量            " + " ".join(map(str, core.parity_vector(n))))


def _random(count: int, digits: int, seed: int, csv_path: Path | None) -> None:
    """随机大数：抽样计算总停时与峰值。"""
    # 只用于可复现抽样，不涉及安全用途
    rng = random.Random(seed)  # noqa: S311
    lo = max(1, 10 ** (digits - 1))
    hi = 10**digits - 1
    start = lo if lo % 2 else lo + 1  # 只取奇数，避开"偶数第一步就折半"的平凡情形
    rows = []
    print(f"随机大数：{count} 个 {digits} 位奇数（随机种子 {seed}）")
    print(f"{'n':>20}  {'总停时':>8}  {'峰值':>24}")
    for _ in range(count):
        n = rng.randrange(start, hi + 1, 2)
        seq = core.trajectory(n)
        rows.append((n, len(seq) - 1, max(seq)))
        print(f"{n:>20}  {rows[-1][1]:>8}  {rows[-1][2]:>24,}")
    steps = [r[1] for r in rows]
    peaks = [r[2] for r in rows]
    print(f"  总停时 最大 {max(steps):,} / 平均 {sum(steps) / len(steps):.1f}；峰值 最大 {max(peaks):,}")
    if csv_path is not None:
        csv_path.write_text(
            "seed,steps,peak\n" + "".join(f"{n},{s},{p}\n" for n, s, p in rows), encoding="utf-8"
        )
        print("  结果已写入：", csv_path)


def _tree(limit: int, csv_path: Path | None) -> None:
    """反树：从 1 逆向 BFS 生成 ≤ limit 的数，并与正向峰值 / 停时逐项核对。"""
    t0 = time.perf_counter()
    depths = core.reverse_tree(limit)
    elapsed = time.perf_counter() - t0
    by_depth: dict[int, int] = {}
    for d in depths.values():
        by_depth[d] = by_depth.get(d, 0) + 1
    print(
        f"反树（从 1 逆向 BFS，只保留 n ≤ {limit:,}）："
        f"节点 {len(depths):,} 个，最大深度 {max(depths.values())}，用时 {elapsed:.2f}s"
    )
    print("  树上节点 = 「整条正向轨道都不超过 limit」的数，即 peak(n) ≤ limit")
    top = min(TREE_LEVELS, max(by_depth))
    print("  每层节点数：" + "，".join(f"d={d}: {by_depth.get(d, 0):,}" for d in range(top + 1)))

    ns = np.arange(1, limit + 1, dtype=np.uint64)
    peaks = fast.peaks(ns)
    expected = {int(n) for n, p in zip(ns, peaks, strict=True) if int(p) <= limit}
    print(f"  与正向峰值一致（{len(expected):,} 个 n 满足 peak(n) ≤ limit）：{expected == set(depths)}")
    nodes = np.array(sorted(depths), dtype=np.uint64)
    steps = fast.total_stopping_times(nodes).astype(np.int64)
    dep = np.array([depths[int(n)] for n in nodes], dtype=np.int64)
    print(f"  逆向深度 = 正向总停时：{bool(np.array_equal(steps, dep))}")
    if csv_path is not None:
        csv_path.write_text(
            "n,depth\n" + "".join(f"{n},{d}\n" for n, d in sorted(depths.items())), encoding="utf-8"
        )
        print("  反树已写入：", csv_path)


def _qx(n: int | None, q: int, lo: int, hi: int, max_steps: int, csv_path: Path | None) -> None:
    """qx+1 变体：分析单个种子，或扫描区间统计循环 / 疑似发散。"""
    if n is not None:
        seq, cycle_start = core.qx_trajectory(n, q, max_steps=max_steps)
        head = " → ".join(map(str, seq[:MAX_TRAJECTORY_PRINT]))
        tail = " …" if len(seq) > MAX_TRAJECTORY_PRINT else ""
        print(f"q = {q}，n = {n}")
        print(f"  轨迹（{len(seq)} 项）：{head}{tail}")
        if cycle_start is None:
            print(f"  未在 {max_steps:,} 步内进入循环（疑似发散），峰值 {max(seq):,}")
        else:
            length = len(seq) - cycle_start
            print(f"  结局：循环，长度 {length}，起点 {seq[cycle_start]:,}；峰值 {max(seq):,}")
        return

    rows = []
    for seed in range(lo, hi + 1):
        seq, cycle_start = core.qx_trajectory(seed, q, max_steps=max_steps)
        rows.append((seed, seq, cycle_start))
    cycles: dict[int, int] = {}
    unfinished = 0
    for _, seq, cycle_start in rows:
        if cycle_start is None:
            unfinished += 1
        else:
            length = len(seq) - cycle_start
            cycles[length] = cycles.get(length, 0) + 1
    print(f"q = {q}，扫描 n = {lo:,}~{hi:,}（max_steps = {max_steps:,}）：")
    print(f"  进入循环 {len(rows) - unfinished:,} 个；循环长度分布：{dict(sorted(cycles.items()))}")
    print(f"  未进入循环 {unfinished:,} 个（疑似发散）")
    if csv_path is not None:
        lines = ["n,outcome,cycle_length,peak,steps"]
        for seed, seq, cycle_start in rows:
            outcome = "unfinished" if cycle_start is None else "cycle"
            length = 0 if cycle_start is None else len(seq) - cycle_start
            lines.append(f"{seed},{outcome},{length},{max(seq)},{len(seq) - 1}")
        csv_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("  结果已写入：", csv_path)


def _add_accel(sp: argparse.ArgumentParser) -> None:
    sp.add_argument(
        "n", type=positive_int, nargs="?", default=DEFAULT_N, help=f"起始种子（默认 {DEFAULT_N}）"
    )
    sp.add_argument("--full", action="store_true", help="打印完整奇偶向量与加速轨迹")


def _add_random(sp: argparse.ArgumentParser) -> None:
    sp.add_argument("--count", type=positive_int, default=20, help="样本个数（默认 20）")
    sp.add_argument(
        "--digits",
        type=bounded_int(maximum=MAX_RANDOM_DIGITS, label="--digits"),
        default=18,
        help=f"十进制位数（默认 18，最多 {MAX_RANDOM_DIGITS}）",
    )
    sp.add_argument("--seed", type=int, default=0, help="随机种子（默认 0，便于复现）")
    sp.add_argument("--csv", type=Path, default=None, help="把结果写成 CSV（seed,steps,peak）")


def _add_tree(sp: argparse.ArgumentParser) -> None:
    sp.add_argument("--limit", type=positive_int, default=100_000, help="节点上界（默认 100,000）")
    sp.add_argument("--csv", type=Path, default=None, help="把 (n, 深度) 写成 CSV")


def _add_qx(sp: argparse.ArgumentParser) -> None:
    sp.add_argument(
        "n", type=positive_int, nargs="?", default=None, help="只分析这一个种子（省略则扫描区间）"
    )
    sp.add_argument("--q", type=positive_int, default=5, help="q 值（默认 5）")
    sp.add_argument("--lo", type=positive_int, default=1, help="扫描起始种子（默认 1）")
    sp.add_argument("--hi", type=positive_int, default=100, help="扫描结束种子（默认 100）")
    sp.add_argument(
        "--max-steps", type=positive_int, default=10_000, metavar="N", help="最大步数（默认 10,000）"
    )
    sp.add_argument(
        "--csv", type=Path, default=None, help="扫描结果写成 CSV（n,outcome,cycle_length,peak,steps）"
    )


def _run_accel(_parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    _accel(args.n, full=args.full)


def _run_random(_parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    _random(args.count, args.digits, args.seed, args.csv)


def _run_tree(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    require_seed_budget(parser, args.limit, hint="反树节点上界过大，请降低 --limit")
    _tree(args.limit, args.csv)


def _run_qx(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    require_lo_le_hi(parser, args.lo, args.hi)
    require_seed_budget(parser, args.hi - args.lo + 1, hint="扫描区间过大，请降低 --hi")
    _qx(args.n, args.q, args.lo, args.hi, args.max_steps, args.csv)


COMMANDS = [
    Command("accel", "加速映射与奇偶向量分析", _add_accel, _run_accel),
    Command("random", "随机大数：抽样并统计总停时 / 峰值", _add_random, _run_random),
    Command("tree", "反树（逆映射）：从 1 逆向生成，限 n ≤ LIMIT", _add_tree, _run_tree),
    Command("qx", "qx+1 变体：比较 q = 3 / 5 / 7 / 9 的循环与疑似发散", _add_qx, _run_qx),
]
