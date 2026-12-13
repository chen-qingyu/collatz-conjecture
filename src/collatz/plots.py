"""五张图的绘制与保存（Agg 后端，输出 PNG 等）。

图 1：种子区间上的序列峰值折线图
图 2：单个种子的完整轨迹
图 3：停时分布直方图
图 4：序列峰值的二维密度热图（"Collatz 条纹"）
图 5：mod 2^k 奇残类的停时累积分布
"""

import math
from pathlib import Path
from typing import TYPE_CHECKING

import matplotlib as mpl

mpl.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.colors import LogNorm
from matplotlib.ticker import LogLocator, MaxNLocator, StrMethodFormatter

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from matplotlib.figure import Figure

DEFAULT_DPI = 160

# 点数超过这个量级就丢掉标记点、减细线宽，否则既慢又糊成一团
_DENSE_POINTS = 5000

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
            return round(mult * magnitude)
    return round(10 * magnitude)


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
            return max(1, round(mult * magnitude))
    return max(1, round(10 * magnitude))


def _x_ticks(lo: float, hi: float, step: int) -> list[int]:
    start = math.ceil(lo / step) * step
    return list(range(int(start), int(hi) + 1, step))


def _style_axes(
    ax, *, xlim: tuple[float, float], ylim: tuple[float, float], logx: bool = False, logy: bool = False
) -> None:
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


def _annotate(
    ax,
    x: float,
    y: float,
    text: str,
    *,
    offset: tuple[float, float],
    relpos: tuple[float, float] | None = None,
) -> None:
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
    if len(ns) > _DENSE_POINTS:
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
    tops = [n for n, v in zip(ns, peaks, strict=True) if v == top]
    _annotate(
        ax, tops[0], top, f"最大峰值 {_sci(top)}：n = {'/'.join(_sci(t) for t in tops)}", offset=(-42, -12)
    )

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
    ax.plot(range(len(seq)), seq, color=_GREEN, linewidth=1.4, marker="o", markersize=1.6)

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

    _annotate(ax, k_top, top, f"全程峰值 {top}（$k = {k_top}$）", offset=(-42, -12), relpos=(1.0, 0.0))

    # 末点：与峰值标注同款（白底框 + 短箭头 + 文字在左）；
    # 末点几乎贴着横轴，文字略上移，箭头仍从框右下角向右指
    ax.plot(k_end, seq[-1], "o", color=_RED, markersize=3, zorder=5)
    _annotate(ax, k_end, seq[-1], f"落回 1（$k = {k_end}$）", offset=(-42, 24), relpos=(1.0, 0.0))

    fig.tight_layout()
    return fig


def figure_stopping_hist(
    values: Sequence[int],
    *,
    label: str = "总停时",
    dpi: int = DEFAULT_DPI,
    title: str | None = None,
) -> Figure:
    """图 3：停时分布直方图，每个整数一步一柱，并标出众数。

    ``values`` 是种子 1~N 的停时指标；``label`` 只影响轴标签和标题。
    """
    arr = np.asarray(values, dtype=np.float64)
    if arr.size == 0:
        raise ValueError("values 不能为空")
    lo, hi = int(arr.min()), int(arr.max())

    fig, ax = plt.subplots(figsize=(10, 5.6), dpi=dpi)
    bins = np.arange(lo - 0.5, hi + 1.5)
    counts, _edges, _patches = ax.hist(arr, bins=bins, color=_BLUE, edgecolor="white", linewidth=0.4)

    # 众数：整数步长下第 i 个柱子对应取值 lo + i
    peak_index = int(np.argmax(counts))
    mode = lo + peak_index
    ax.axvline(mode, color=_RED, linestyle="--", linewidth=1.2)
    ax.annotate(
        f"众数 {mode:,}（{int(counts[peak_index]):,} 个种子）",
        xy=(mode, counts[peak_index]),
        xytext=(8, -14),
        textcoords="offset points",
        color=_RED,
        fontsize=10,
    )
    ax.set_xlabel(label)
    ax.set_ylabel("种子个数")
    ax.set_title(title or f"Collatz 猜想：n = 1~{arr.size:,} 的{label}分布")
    ax.set_xlim(lo - 1, hi + 1)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=6, steps=[1, 2, 5, 10], integer=True))
    ax.grid(which="major", axis="y", alpha=0.35, linestyle="--")
    fig.tight_layout()
    return fig


def figure_stripes(
    ns: Sequence[int],
    peaks: Sequence[int],
    *,
    dpi: int = DEFAULT_DPI,
    title: str | None = None,
) -> Figure:
    """图 4：n 与峰值的二维密度热图（"Collatz 条纹"）。

    横向是种子，纵向是 log10(峰值)，颜色是落在该格里的种子个数；
    条纹来自不同 n 汇入同一条 3x+1 上升链，峰值集中在若干条带上。
    """
    n = np.asarray(ns, dtype=np.float64)
    p = np.asarray(peaks, dtype=np.float64)
    if n.size == 0:
        raise ValueError("ns 不能为空")
    if n.size != p.size:
        raise ValueError("ns 与 peaks 长度必须一致")

    logp = np.log10(p)
    # 下界取 0.5% 分位：n 很小时峰值也小，留全量程会让画面下半截空掉
    lo = math.floor(float(np.percentile(logp, 0.5)))
    hi = math.ceil(float(logp.max()))
    fig, ax = plt.subplots(figsize=(11, 6.4), dpi=dpi)
    xbins = min(2000, max(16, n.size // 200))
    h = ax.hist2d(
        n,
        logp,
        bins=(xbins, 480),
        range=((float(n.min()), float(n.max())), (lo, hi)),
        norm=LogNorm(vmin=1),
        cmap="inferno",
    )
    fig.colorbar(h[3], ax=ax, pad=0.015).set_label("种子个数（对数色标）")

    ax.set_xlabel("起始种子 $n$")
    ax.set_ylabel("序列峰值（$\\log_{10}$ 刻度）")
    step = max(1, math.ceil((hi - lo) / 6))
    ticks = list(range(lo, hi + 1, step))
    ax.set_yticks(ticks)
    ax.set_yticklabels([f"$10^{{{k}}}$" for k in ticks])
    ax.set_title(title or f"Collatz 条纹：n = 1~{int(n.max()):,} 的序列峰值分布")
    ax.xaxis.set_major_locator(MaxNLocator(nbins=8))
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    fig.tight_layout()
    return fig


def figure_residue_dist(
    series: Sequence[tuple[int, Sequence[int]]],
    *,
    max_stop: int | None = None,
    dpi: int = DEFAULT_DPI,
    title: str | None = None,
) -> Figure:
    """图 5：mod 2^k 奇残类的停时累积分布随 k 的收敛。

    ``series`` 的每一项是 (k, 该模数下所有奇残类的停时)；纵轴是"停时不大于 x
    的残类占比"，不同 k 的曲线越靠越近就说明分布收敛。``max_stop`` 限制横轴上限。
    """
    if not series:
        raise ValueError("series 不能为空")
    fig, ax = plt.subplots(figsize=(10, 5.6), dpi=dpi)
    colors = mpl.colormaps["viridis"](np.linspace(0.15, 0.85, len(series)))
    for (k, values), color in zip(series, colors, strict=True):
        arr = np.asarray(values, dtype=np.int64)
        if arr.size == 0:
            raise ValueError(f"k = {k} 的停时序列为空")
        lo, hi = int(arr.min()), int(arr.max())
        counts = np.bincount(arr - lo, minlength=hi - lo + 1)
        ax.plot(
            np.arange(lo, hi + 1),
            np.cumsum(counts) / arr.size,
            color=color,
            linewidth=1.6,
            drawstyle="steps-post",
            label=f"k = {k}（{arr.size:,} 个残类）",
        )
    ax.set_xlabel("停时（首次降到起点以下）")
    ax.set_ylabel("停时不大于 x 的残类占比")
    ax.set_title(title or "mod 2^k 奇残类上的停时累积分布")
    ax.set_ylim(0, 1.05)
    if max_stop is not None:
        ax.set_xlim(0, max_stop)
    ax.legend()
    ax.grid(which="major", alpha=0.35, linestyle="--")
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
