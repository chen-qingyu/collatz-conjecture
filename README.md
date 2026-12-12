# Collatz 猜想 · 好玩项目

代码层用 Python 探索 Collatz 序列，数学层计划用 Lean 形式化。

## 环境

| 组件 | 版本 / 位置 |
| --- | --- |
| Python | ≥ 3.14（本机 3.14.5，`%LOCALAPPDATA%\Python\bin`，pymanager 管理） |
| uv | 0.11.14，`uv run` 是唯一入口；锁文件不入库 |
| matplotlib | 3.11.2（Agg 后端） |
| 中文字体 | Microsoft YaHei（`WenQuanYi Micro Hei` 等作为多平台兜底候选） |
| Lean | 尚未安装，见 `lean/README.md` |

## 目录

```
collatz-conjecture/
├── src/collatz/
│   ├── __init__.py      # 包入口，导出核心函数
│   ├── core.py          # T、轨迹、峰值、总停时、停时、奇偶向量
│   ├── fast.py          # 批量峰值加速后端（C / NumPy / 纯 Python）
│   ├── _fast.c          # C 内核，首次运行时用 gcc 现场编译
│   ├── plots.py         # 图 1 / 图 2 的绘制与保存（自动刻度、字体探测）
│   └── cli.py           # 命令行入口（stats / peaks / trajectory / figures）
├── tests/
│   ├── test_core.py     # 数学性质与已知数值
│   ├── test_fast.py     # 三种计算后端结果一致
│   ├── test_seeds.py    # 抽样策略
│   ├── test_plots.py    # 绘图参数、自动刻度与保存
│   └── test_cli.py      # 命令行参数解析与端到端出图
├── figures/             # 默认输出目录
├── lean/                # 数学层（Lean 4），暂为规划文档
├── papers/              # 收集的论文与配套代码，按来源分目录（如 zenodo-25077247/）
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
uv run collatz stats 27

# 图 1：任意种子区间的峰值，纵轴/横轴刻度自动取整
uv run collatz peaks --lo 1 --hi 500
uv run collatz peaks --lo 1 --hi 5000 --logy          # 对数纵轴
uv run collatz peaks --lo 1 --hi 5000 --logx --logy   # 双对数（log-log）
uv run collatz peaks --lo 1 --hi 50 --out figures/peaks.svg --dpi 200

# 图 2：任意种子的完整轨迹
uv run collatz trajectory 97

# 两图一起出：共用同一纵轴高度，方便上下对照
uv run collatz figures --lo 1 --hi 50 -n 27 --out-dir figures

# 测试：默认 xdist 并行，调试时加 -n 0 串行
uv run pytest
uv run pytest -n 0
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
| `--samples N` | peaks | 只算 N 个抽样种子；`--logx` 时按对数间隔取点，否则均匀间隔 |

`--hi` 接受科学计数法，例如 `--hi 1e12`。

默认文件名：`fig1_peaks_<lo>-<hi>[-s<N>][-logx|-logy|-loglog].png`、`fig2_trajectory_<n>[-logy].png`，
线性与对数版不会互相覆盖。轨迹图的横轴是步数 k（从 0 起），因此 `--logx` 只作用于 peaks。

## 开发

```bash
uv sync            # 建 .venv 并装依赖 + dev 组；锁文件不入库，靠版本区间与测试兜底
uv run ruff check  # 规则集 select = ["ALL"]，豁免逐条写在 pyproject.toml
uv run ruff format # 行宽 110
uv run pytest      # 默认 4 个 worker 并行；调试时 uv run pytest -n 0
```

提交前全局 pre-commit 钩子会跑 lint + format；临时跳过可在仓库根放 `.no-ruff-hook`
文件，或 `git commit --no-verify`。

为什么默认是 4 而不是 `-n auto`：本机 16 核、29 个测试，每个 worker 都要导入一次
matplotlib，实测 `-n 4` 2.9 s、串行 4.0 s、`-n auto` 4.9 s（各跑 3 次取中位）。

## 性能与大区间

图 1 的计算瓶颈是"每个种子走一遍轨道"。`peaks` 按 C → NumPy → 纯 Python 的顺序
自动选择后端（无需指定），配合 `--samples` 抽样，10^12 量级也能秒级出图：

```bash
# 1~10^12，取 100 万个对数间隔的种子，双对数坐标
uv run collatz peaks --lo 1 --hi 1e12 --samples 1000000 --logx --logy
```

实测（本机 16 核 Windows / Python 3.14，100 万个种子，1\~10^12 对数取样）：

| 后端 | 用时 | 说明 |
| --- | --- | --- |
| `c` | ≈ 0.6 s | 首次运行时用 gcc 编译 `_fast.c` 到 `src/collatz/_build/`，之后直接加载 |
| `numpy` | ≈ 15 s | 所有种子向量化逐轮推进，没有编译器时的默认退路 |
| `python` | ≈ 15 s | 纯循环，只作对照 |

三种后端结果逐位一致，`tests/test_fast.py` 会互相校验。编译产物目录已加入 `.gitignore`；
找不到 gcc 时自动退到 NumPy，不影响使用。

为什么不用逐一遍历：区间到 10^12 时全量是 10^12 条轨道，不可行也没必要。`--samples`
按对数（配合 `--logx`）或均匀间隔取样，保留整体形状、包络和记录点。抽样不是必填项，
不抽样就逐个算；但一次最多算 2000 万个种子（每种子约 160 B，实测 1e7 个种子峰值
1.7 GB，2000 万个约 3 GB），超过会直接报错并要求抽样，免得 `np.arange` 先把内存吃光。

## 两张图

**图 1** `figures/fig1_peaks_1-50.png`：n = 1\~50 的序列峰值 `max_k a_k`。
最大峰值 9232，出现在 n = 27 / 31 / 41 / 47（这几条轨迹在 9232 附近汇合）。

**图 2** `figures/fig2_trajectory_27.png`：n = 27 从 a_0 落到 a_111 = 1 的完整轨迹。
共 111 步，全程峰值 9232，出现在 k = 77；第 96 步首次降到 27 以下。

两图纵轴默认都是 0\~10000（峰值 9232 自动取整后的好看上限），高度一致，方便直接对照。
种子区间拉大到上千后，峰值会散布在 10^2\~10^7 之间，这时加 `--logy` 换成对数纵轴：
每个数量级占同样高度，早期的细节和零星的大峰值都能看见。若种子区间本身也跨数量级
（比如 1\~10^6），再叠加 `--logx` 就是双对数坐标，n 方向的结构同样能展开。

## 研究资料

- `papers/zenodo-25077247/`：预印本《FR (Function-of-R) Decoupling-by-Bisection Framework》
  （Zenodo，DOI [10.5281/zenodo.25077247](https://doi.org/10.5281/zenodo.25077247)）的中英文 PDF、
  配套 `collatz.c` 与 `FR_Collatz.lean`。这是框架性预印本，本身不证明 Collatz 猜想，
  详见该目录的 README。

## 下一步可玩

- 记录值：总停时 / 峰值 / 停时的 record 序列，对比 OEIS 上的已知数据
- 停时分布直方图、n 到 10^6 的峰值热图（经典"Collatz 条纹"）
- 加速映射 `n ↦ (3n+1)/2^ν` 与奇偶向量（parity vector）分析
- 残类 mod 2^k 上的停时统计
- 随机大数 / 反树（逆映射）生成轨迹
- 形式化：见 `lean/README.md`
