# Collatz 猜想 · 好玩项目

代码层用 Python 探索 Collatz 序列，数学层计划用 Lean 形式化。

## 环境

| 组件 | 版本 / 位置 |
| --- | --- |
| Python | ≥ 3.14（本机 3.14.5，`%LOCALAPPDATA%\Python\bin`，pymanager 管理） |
| matplotlib | 3.11.2（Agg 后端） |
| 中文字体 | Microsoft YaHei（`WenQuanYi Micro Hei` 等作为多平台兜底候选） |
| Lean | 尚未安装，见 `lean/README.md` |

## 目录

```
collatz-conjecture/
├── collatz/
│   ├── __init__.py      # 包入口，导出核心函数
│   ├── core.py          # T、轨迹、峰值、总停时、停时、奇偶向量
│   ├── plots.py         # 图 1 / 图 2 的绘制与保存（自动刻度、字体探测）
│   └── __main__.py      # 命令行入口（stats / peaks / trajectory / figures）
├── tests/
│   ├── test_core.py     # 数学性质与已知数值
│   ├── test_plots.py    # 绘图参数、自动刻度与保存
│   └── test_cli.py      # 命令行参数解析与端到端出图
├── figures/             # 默认输出目录
├── lean/                # 数学层（Lean 4），暂为规划文档
├── pyproject.toml
└── README.md
```

## 记号

与 3x+1 / Collatz 文献惯例一致：

- `n`：起始种子（正整数）
- `T`：Collatz 映射，`T(n) = n/2`（n 偶），`T(n) = 3n+1`（n 奇）
- `k`：迭代次数（步数）
- `a_k = T^k(n)`，特别地 `a_0 = n`

> "3x+1" 里的 `x` 是映射的哑变量，不用作种子符号。

## 用法

```bash
# 统计：某个种子的轨迹长度、峰值、停时、奇偶向量
python -m collatz stats 27

# 图 1：任意种子区间的峰值，纵轴/横轴刻度自动取整
python -m collatz peaks --lo 1 --hi 500
python -m collatz peaks --lo 1 --hi 5000 --logy          # 对数纵轴
python -m collatz peaks --lo 1 --hi 5000 --logx --logy   # 双对数（log-log）
python -m collatz peaks --lo 1 --hi 50 --out figures/peaks.svg --dpi 200

# 图 2：任意种子的完整轨迹
python -m collatz trajectory 97

# 两图一起出：共用同一纵轴高度，方便上下对照
python -m collatz figures --lo 1 --hi 50 -n 27 --out-dir figures

# 测试
python -m unittest discover -s tests -v
```

| 选项 | 作用于 | 说明 |
| --- | --- | --- |
| `--lo` / `--hi` | peaks, figures | 图 1 的种子区间，默认 1 / 50 |
| 位置参数 `n` / `-n` | trajectory / figures | 图 2 的种子，默认 27 |
| `--out` | peaks, trajectory | 输出文件；传目录则写入默认文件名；后缀决定格式（png/svg/pdf…） |
| `--out-dir` | figures | 输出目录，默认 `figures/` |
| `--dpi` | 全部 | 输出分辨率，默认 160 |
| `--ylim MIN,MAX` | 全部 | 纵轴范围；缺省按数据自动取整，`figures` 会让两图共用 |
| `--logy` | 全部 | 纵轴取对数（10 的整数次幂为刻度，带次级网格）；文件名加 `-logy` |
| `--logx` | peaks | 横轴取对数；与 `--logy` 同开即双对数，文件名加 `-logx` / `-loglog` |

默认文件名：`fig1_peaks_<lo>-<hi>[-logx|-logy|-loglog].png`、`fig2_trajectory_<n>[-logy].png`，
线性与对数版不会互相覆盖。轨迹图的横轴是步数 k（从 0 起），因此 `--logx` 只作用于 peaks。

编程调用同样参数化：

```python
from collatz import core, plots

plots.configure()                                   # 选中文字体
ns = list(range(1, 101))
fig = plots.figure_peaks(ns, [core.peak(n) for n in ns], ylim=(0, 50_000), dpi=120)
plots.save(fig, "figures/peaks_1-100.svg")          # 后缀决定格式

seq = core.trajectory(97)
plots.save(plots.figure_trajectory(97, seq), "figures/traj_97.png")
```

## 两张图

**图 1** `figures/fig1_peaks_1-50.png`：n = 1~50 的序列峰值 `max_k a_k`。
最大峰值 9232，出现在 n = 27 / 31 / 41 / 47（这几条轨迹在 9232 附近汇合）。

**图 2** `figures/fig2_trajectory_27.png`：n = 27 从 a_0 落到 a_111 = 1 的完整轨迹。
共 111 步，全程峰值 9232，出现在 k = 77；第 96 步首次降到 27 以下。

两图纵轴默认都是 0~10000（峰值 9232 自动取整后的好看上限），高度一致，方便直接对照。
种子区间拉大到上千后，峰值会散布在 10^2~10^7 之间，这时加 `--logy` 换成对数纵轴：
每个数量级占同样高度，早期的细节和零星的大峰值都能看见。若种子区间本身也跨数量级
（比如 1~10^6），再叠加 `--logx` 就是双对数坐标，n 方向的结构同样能展开。

## 下一步可玩

- 记录值：总停时 / 峰值 / 停时的 record 序列，对比 OEIS 上的已知数据
- 停时分布直方图、n 到 10^6 的峰值热图（经典"Collatz 条纹"）
- 加速映射 `n ↦ (3n+1)/2^ν` 与奇偶向量（parity vector）分析
- 残类 mod 2^k 上的停时统计
- 随机大数 / 反树（逆映射）生成轨迹
- 形式化：见 `lean/README.md`
