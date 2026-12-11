"""两张图的绘制与保存（Agg 后端，输出 PNG）。

图 1：n = 1~50 的序列峰值折线图
图 2：n = 27 从 a_0 到 a_111 = 1 的完整轨迹
"""

from collections.abc import Sequence
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.figure import Figure

__all__ = ["configure", "figure_peaks", "figure_trajectory", "save"]

# 两图全程峰值相同（9232），纵轴统一到同一范围与刻度，便于直接对照
Y_TOP, Y_STEP = 10_000, 2_000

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


def _style_axes(ax) -> None:
    ax.set_ylim(0, Y_TOP)
    ax.set_yticks(range(0, Y_TOP + 1, Y_STEP))
    ax.grid(alpha=0.35, linestyle="--")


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


def figure_peaks(ns: Sequence[int], peaks: Sequence[int]) -> Figure:
    """图 1：种子 n 与序列峰值 max_k a_k 的折线图。"""
    if len(ns) != len(peaks):
        raise ValueError("ns 与 peaks 长度必须一致")
    fig, ax = plt.subplots(figsize=(10, 5.6), dpi=160)
    ax.plot(ns, peaks, color=_BLUE, linewidth=1.6, marker="o", markersize=3.6)

    ax.set_xlabel("起始种子 $n$")
    ax.set_ylabel("序列峰值")
    ax.set_title(f"Collatz 猜想：n = {ns[0]}~{ns[-1]} 的序列峰值")
    # set_xticks 会自动扩展坐标范围以容纳刻度，故先设刻度、后固定 xlim
    ax.set_xticks(range(0, ns[-1] + 1, 5))
    ax.set_xlim(0, ns[-1])
    _style_axes(ax)

    top = max(peaks)
    tops = [n for n, v in zip(ns, peaks) if v == top]
    _annotate(ax, tops[0], top, f'最大峰值 {top}：n = {"/".join(map(str, tops))}',
              offset=(-42, -12))

    fig.tight_layout()
    return fig


def figure_trajectory(n: int, seq: Sequence[int]) -> Figure:
    """图 2：单个种子的完整轨迹 a_0 ... a_k（末项应为 1）。"""
    k_end = len(seq) - 1
    top = max(seq)
    k_top = seq.index(top)

    fig, ax = plt.subplots(figsize=(11, 5.6), dpi=160)
    ax.plot(range(len(seq)), seq, color=_GREEN, linewidth=1.4,
            marker="o", markersize=1.6)

    ax.set_xlabel("迭代步数 $k$")
    ax.set_ylabel("序列值")
    ax.set_title(f"Collatz 序列：n = {n} 的完整轨迹")
    # 每 10 步一个刻度，但丢掉离末点太近的那个，防止 110/111 标签重叠
    xticks = [k for k in range(0, k_end + 1, 10) if k_end - k > 5] + [k_end]
    ax.set_xticks(xticks)
    ax.set_xlim(0, k_end)
    _style_axes(ax)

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
    """保存并关闭图形，返回实际写入的路径。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return path
