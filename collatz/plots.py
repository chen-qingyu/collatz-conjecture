"""两张图的绘制与保存（Agg 后端，输出 PNG 等）。

图 1：种子区间上的序列峰值折线图
图 2：单个种子的完整轨迹
"""

import math
from collections.abc import Iterable, Sequence
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.figure import Figure
from matplotlib.ticker import LogLocator, MaxNLocator

__all__ = [
    "DEFAULT_DPI",
    "configure",
    "nice_upper",
    "nice_ylim",
    "nice_log_ylim",
    "figure_peaks",
    "figure_trajectory",
    "save",
]

DEFAULT_DPI = 160

# 优先用本机可用的中文字体；DejaVu Sans 作为兜底
_CJK_FONTS = (
    "Microsoft YaHei",
    "Microsoft YaHei UI",
    "SimHei",
    "Noto Sans CJK SC",
    "Source Han Sans SC",
    "WenQuanYi Micro Hei",
    "PingFang SC",
)

_BLUE, _GREEN, _RED = "#2b6cb0", "#2f855a", "#c53030"


def configure() -> str | None:
    """设置中文字体与负号样式，返回实际选中的中文字体名（找不到则为 None）。"""
    available = {f.name for f in font_manager.fontManager.ttflist}
    font = next((name for name in _CJK_FONTS if name in available), None)
    plt.rcParams["font.sans-serif"] = ([font] if font else []) + ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    return font


def nice_upper(value: float) -> int:
    """不小于 value 的"好看"纵轴上限，如 9232 -> 10000、52 -> 60。"""
    if value <= 0:
        return 1
    magnitude = 10 ** math.floor(math.log10(value))
    for mult in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        if mult * magnitude >= value:
            return int(round(mult * magnitude))
    return int(round(10 * magnitude))


def nice_ylim(values: Iterable[int]) -> tuple[int, int]:
    """由数据算出线性纵轴范围 (0, 上限)，便于多张图共用同一高度。"""
    return 0, nice_upper(max(values))


def nice_log_ylim(values: Iterable[int]) -> tuple[int, int]:
    """由数据算出对数纵轴范围 (1, 10^k)，让每个数量级都占同样的高度。"""
    top = max(values)
    if top <= 1:
        return 1, 10
    return 1, 10 ** math.ceil(math.log10(top))


def _nice_step(span: float, target: int = 10) -> int:
    """把 span 约分成 target 段时，取整到 1/2/5×10^k 的刻度步长。"""
    if span <= 0:
        return 1
    raw = span / target
    magnitude = 10 ** math.floor(math.log10(raw))
    for mult in (1, 2, 5):
        if mult * magnitude >= raw:
            return max(1, int(round(mult * magnitude)))
    return max(1, int(round(10 * magnitude)))


def _x_ticks(lo: float, hi: float, step: int) -> list[int]:
    start = math.ceil(lo / step) * step
    return list(range(int(start), int(hi) + 1, step))


def _style_axes(ax, *, xlim: tuple[float, float], ylim: tuple[float, float],
                logx: bool = False, logy: bool = False) -> None:
    if logx:
        if xlim[0] <= 0:
            raise ValueError("对数横轴的下限必须大于 0")
        ax.set_xscale("log")
        ax.xaxis.set_major_locator(LogLocator(base=10))
        ax.xaxis.set_minor_locator(LogLocator(base=10, subs=range(2, 10)))
    if logy:
        if ylim[0] <= 0:
            raise ValueError("对数纵轴的下限必须大于 0")
        ax.set_yscale("log")
        ax.yaxis.set_major_locator(LogLocator(base=10))
        ax.yaxis.set_minor_locator(LogLocator(base=10, subs=range(2, 10)))
    else:
        # 优先整十/整千的刻度，避免出现 2.5 这类不直观的步长
        ax.yaxis.set_major_locator(MaxNLocator(nbins=6, steps=[1, 2, 5, 10], integer=True))

    # 单点区间时给一点余量，否则 matplotlib 无法确定缩放范围
    x_lo, x_hi = xlim
    if x_lo == x_hi:
        x_lo, x_hi = (x_lo / 1.1, x_hi * 1.1) if logx else (x_lo - 1, x_hi + 1)
    ax.set_xlim(x_lo, x_hi)
    ax.set_ylim(*ylim)

    ax.grid(which="major", alpha=0.35, linestyle="--")
    ax.grid(which="minor", alpha=0.12, linestyle=":")


def _sci(value: int) -> str:
    """大数用科学计数法（mathtext），小数字保持原样。"""
    if value < 10**6:
        return str(value)
    exp = math.floor(math.log10(value))
    mantissa = value / 10**exp
    return f"${mantissa:.2f}\\times10^{{{exp}}}$"


def _annotate(ax, x: float, y: float, text: str, *, offset: tuple[float, float],
              relpos: tuple[float, float] | None = None) -> None:
    """短箭头标注：文字在 (x, y) 左侧，箭头从左向右指向数据点。

    relpos 指定箭头起点在文字框上的相对位置，(1.0, 0.0) = 框右下角。
    """
    arrow = {"arrowstyle": "->", "color": _RED, "lw": 1.4, "shrinkA": 3, "shrinkB": 3}
    if relpos is not None:
        # 起点精确贴住框角，不留空隙
        arrow.update(relpos=relpos, shrinkA=0)
    ax.annotate(
        text,
        xy=(x, y),
        xytext=offset,
        textcoords="offset points",
        ha="right",
        va="center",
        arrowprops=arrow,
        bbox={"boxstyle": "round,pad=0.3", "fc": "white", "ec": "#e8b4b4", "alpha": 0.9},
        color=_RED,
        fontsize=10,
    )


def figure_peaks(
    ns: Sequence[int],
    peaks: Sequence[int],
    *,
    ylim: tuple[float, float] | None = None,
    logx: bool = False,
    logy: bool = False,
    dpi: int = DEFAULT_DPI,
    title: str | None = None,
) -> Figure:
    """图 1：种子 n 与序列峰值 max_k a_k 的折线图。

    ns 为种子序列（升序），peaks 为对应的峰值；ylim 缺省时按数据自动取整。
    logx / logy 分别让横轴、纵轴取对数；两者同开即双对数坐标。
    """
    if len(ns) != len(peaks):
        raise ValueError("ns 与 peaks 长度必须一致")
    if not ns:
        raise ValueError("ns 不能为空")

    lo_n, hi_n = ns[0], ns[-1]
    fig, ax = plt.subplots(figsize=(10, 5.6), dpi=dpi)
    # 点太多时去掉标记点、减细线宽，否则既慢又糊成一团
    if len(ns) > 5000:
        ax.plot(ns, peaks, color=_BLUE, linewidth=0.8, marker="")
    else:
        ax.plot(ns, peaks, color=_BLUE, linewidth=1.6, marker="o", markersize=3.6)

    ax.set_xlabel("起始种子 $n$")
    ax.set_ylabel("序列峰值")
    ax.set_title(title or f"Collatz 猜想：n = {lo_n}~{hi_n} 的序列峰值")

    if logx:
        xlim = (lo_n, hi_n)
    else:
        step = _nice_step(hi_n - lo_n, 10)
        # 起点离 0 不足一个刻度时，坐标轴从 0 起，观感更自然
        x_lo = 0 if lo_n <= step else lo_n
        xlim = (x_lo, hi_n)
        ax.set_xticks(_x_ticks(x_lo, hi_n, step))

    if ylim is None:
        ylim = nice_log_ylim(peaks) if logy else nice_ylim(peaks)
    _style_axes(ax, xlim=xlim, ylim=ylim, logx=logx, logy=logy)

    top = max(peaks)
    tops = [n for n, v in zip(ns, peaks) if v == top]
    _annotate(ax, tops[0], top,
              f'最大峰值 {_sci(top)}：n = {"/".join(_sci(t) for t in tops)}',
              offset=(-42, -12))

    fig.tight_layout()
    return fig


def figure_trajectory(
    n: int,
    seq: Sequence[int],
    *,
    ylim: tuple[float, float] | None = None,
    logy: bool = False,
    dpi: int = DEFAULT_DPI,
    title: str | None = None,
) -> Figure:
    """图 2：单个种子的完整轨迹 a_0 ... a_k（末项通常为 1）。

    seq 是 trajectory() 的返回值；ylim 缺省时按数据自动取整。
    logy=True 时纵轴取对数，能同时看清早期小值和后期峰值。
    """
    if not seq:
        raise ValueError("seq 不能为空")
    k_end = len(seq) - 1
    top = max(seq)
    k_top = seq.index(top)

    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=dpi)
    ax.plot(range(len(seq)), seq, color=_GREEN, linewidth=1.4,
            marker="o", markersize=1.6)

    ax.set_xlabel("迭代步数 $k$")
    ax.set_ylabel("序列值")
    ax.set_title(title or f"Collatz 序列：n = {n} 的完整轨迹")

    # 刻度步长随轨迹长度自适应；逼近末点的那一格换成末点本身，防止标签重叠
    step = _nice_step(k_end, 12)
    xticks = [k for k in range(0, k_end + 1, step) if k_end - k > step / 2] + [k_end]
    ax.set_xticks(xticks)

    if ylim is None:
        ylim = nice_log_ylim(seq) if logy else nice_ylim(seq)
    _style_axes(ax, xlim=(0, k_end), ylim=ylim, logy=logy)

    _annotate(ax, k_top, top, f"全程峰值 {top}（$k = {k_top}$）",
              offset=(-42, -12), relpos=(1.0, 0.0))

    # 末点：与峰值标注同款（白底框 + 短箭头 + 文字在左）；
    # 末点几乎贴着横轴，文字略上移，箭头仍从框右下角向右指
    ax.plot(k_end, seq[-1], "o", color=_RED, markersize=3, zorder=5)
    _annotate(ax, k_end, seq[-1], f"落回 1（$k = {k_end}$）",
              offset=(-42, 24), relpos=(1.0, 0.0))

    fig.tight_layout()
    return fig


def save(fig: Figure, path: str | Path) -> Path:
    """保存并关闭图形，返回实际写入的路径。

    路径没有扩展名时按 PNG 处理；扩展名决定格式（.png/.svg/.pdf 等）。
    """
    path = Path(path)
    if not path.suffix:
        path = path.with_suffix(".png")
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path
