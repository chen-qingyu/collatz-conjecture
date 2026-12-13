"""子命令注册表用的 Command 类型，以及各命令共享的参数与校验。

命令模块只需导出一个 ``COMMANDS`` 列表（若干 ``Command``），
``collatz.cli`` 负责把它们装配成 parser 并按名字分派。
"""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from collatz import plots

if TYPE_CHECKING:
    from collections.abc import Callable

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


@dataclass(frozen=True)
class Command:
    """一个子命令：注册名、帮助文本、参数声明、执行函数。"""

    name: str
    help_text: str
    add_parser: Callable[[argparse.ArgumentParser], None]
    run: Callable[[argparse.ArgumentParser, argparse.Namespace], None]


def positive_int(text: str) -> int:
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


def bounded_int(*, maximum: int, label: str) -> Callable[[str], int]:
    """正整数参数，超过 ``maximum`` 时报错（在解析阶段就拒绝）。"""

    def parse(text: str) -> int:
        value = positive_int(text)
        if value > maximum:
            raise argparse.ArgumentTypeError(f"{label} 最大 {maximum}，收到 {value}")
        return value

    return parse


def ylim_arg(text: str) -> tuple[float, float]:
    parts = text.replace(":", ",").split(",")
    try:
        lo, hi = (float(p) for p in parts)
    except ValueError:
        raise argparse.ArgumentTypeError("格式应为 MIN,MAX，例如 0,10000") from None
    if lo >= hi:
        raise argparse.ArgumentTypeError(f"下限 {lo} 必须小于上限 {hi}")
    return lo, hi


def add_output_options(sp: argparse.ArgumentParser, *, out_help: str) -> None:
    """带纵轴控制的出图命令（peaks / trajectory）共用。"""
    add_file_output(sp, out_help=out_help)
    sp.add_argument(
        "--ylim", type=ylim_arg, default=None, metavar="MIN,MAX", help="纵轴范围，缺省按数据自动取整"
    )
    sp.add_argument("--logy", action="store_true", help="纵轴取对数（峰值跨数量级时更好看）")


def add_file_output(sp: argparse.ArgumentParser, *, out_help: str) -> None:
    """只要文件与分辨率两个选项的命令（直方图 / 热图 / 残类分布）。"""
    sp.add_argument("--out", type=Path, default=None, help=out_help)
    sp.add_argument(
        "--dpi", type=positive_int, default=plots.DEFAULT_DPI, help=f"输出分辨率（默认 {plots.DEFAULT_DPI}）"
    )


def resolve_out(out: Path | None, default: Path) -> Path:
    """--out 给目录时，用默认文件名写进该目录。"""
    if out is None:
        return default
    return out / default.name if out.is_dir() else out


def scale_suffix(*, logx: bool, logy: bool) -> str:
    """文件名区分坐标类型：-logx / -logy / -loglog，线性版不加后缀。"""
    if logx and logy:
        return "-loglog"
    if logx:
        return "-logx"
    if logy:
        return "-logy"
    return ""


def format_seed(n: int) -> str:
    """标题里的大整数用 10^k 或千分位，避免 1000000000000 这种长串。"""
    if n >= 10**6:
        exp = math.floor(math.log10(n))
        if 10**exp == n:
            return f"10^{exp}"
    return f"{n:,}"


def require_lo_le_hi(parser: argparse.ArgumentParser, lo: int, hi: int) -> None:
    if hi < lo:
        parser.error("--hi 不能小于 --lo")


def require_seed_budget(parser: argparse.ArgumentParser, points: int, *, hint: str) -> None:
    """点数超过上限时直接报错，而不是先分配内存再失败。"""
    if points > MAX_SEEDS:
        parser.error(
            f"一次最多算 {MAX_SEEDS:,} 个种子（约 {MAX_SEEDS * BYTES_PER_SEED / 2**30:.1f} GB），"
            f"当前要算 {points:,} 个；{hint}"
        )


def require_min_samples(parser: argparse.ArgumentParser, samples: int | None) -> None:
    if samples is not None and samples < MIN_SAMPLES:
        parser.error(f"--samples 至少为 {MIN_SAMPLES}")
