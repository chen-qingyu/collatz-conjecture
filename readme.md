# Collatz 猜想 · 好玩项目

代码层用 Python 探索 Collatz 序列，数学层计划用 Lean 形式化。

## 缘起

黎曼猜想被证明了，ABC猜想貌似也被证明了，而Collatz猜想还没动静。
前两个猜想其实我只听说过，而Collatz猜想我还真玩过。这个猜想表述其实很简单：对任意正整数，奇数就乘3加1，偶数就除以2，然后一直重复：它断言无论从哪个正整数出发，最后都会掉进 4->2->1 这个循环。很有意思。

在数论中，加法与乘法代表两套算术结构：加法决定数值大小，乘法决定素因子分解。ABC猜想约束的是单次加乘运算的边界，而Collatz猜想却将两者耦合进同一个离散动力系统中无限迭代——并断言了整个系统唯一的全局吸引子。即便每一步的状态转移规则完全确定，系统的长期轨道依然高度不可预测。

更本质的障碍在于逻辑复杂度的跃升。验证某个具体的初始值能否落入这个全局吸引子，就像一次停机测试。但Collatz要求的是全称命题——对所有正整数无一例外成立。这相当于将无穷多个未知的停机等待叠加在了一起。即便引入停机神谕，能够直接判定单个输入是否收敛，也无法直接推导出全局的证明。穷举再多例子也无法替代整个系统的形式化验证。

Collatz猜想根本不是一个常规的数学猜想，其背后连着的极有可能是数学中一片尚未绘制地图的新大陆。

## 环境

| 组件 | 版本 / 位置 |
| --- | --- |
| Python | ≥ 3.14（本机 3.14.5，`%LOCALAPPDATA%\Python\bin`，pymanager 管理） |
| uv | 0.11.14，`uv run` 是唯一入口；锁文件不入库 |
| matplotlib | 3.11.2（Agg 后端） |
| 中文字体 | Microsoft YaHei（`WenQuanYi Micro Hei` 等作为多平台兜底候选） |
| Lean | 4.36.0 + Mathlib v4.36.0（elan / lake 管理；在 `lean/` 下 `lake build`），见 `lean/README.md` |

## 目录

```
collatz-conjecture/
├── src/collatz/
│   ├── __init__.py      # 包入口（仅说明，不对外导出 API）
│   ├── core.py          # T、轨迹、峰值、停时、奇偶向量、加速映射、仿射状态、逆映射
│   ├── fast.py          # 批量指标的加速后端（C / NumPy / 纯 Python）
│   ├── _fast.c          # C 内核，首次运行时用 gcc 现场编译
│   ├── oeis.py          # 三组记录序列的 OEIS 已知前缀（离线对照）
│   ├── plots.py         # 五张图的绘制与保存（自动刻度、字体探测）
│   └── cli/             # 命令行入口：命令注册表 + 按主题分模块
│       ├── __init__.py  # 装配 parser、按名字分派
│       ├── base.py      # Command 类型与共享参数/校验
│       ├── basic.py     # stats / peaks / trajectory
│       ├── analysis.py  # records / hist / stripes / residues
│       └── explore.py   # accel / random / tree / qx
├── tests/
│   ├── test_core.py     # 数学性质与已知数值
│   ├── test_fast.py     # 三种计算后端结果一致
│   ├── test_records.py  # 记录点与 OEIS 已知前缀对照
│   ├── test_seeds.py    # 抽样策略
│   ├── test_plots.py    # 绘图参数、自动刻度与保存
│   └── test_cli.py      # 命令行参数解析与各子命令端到端
├── figures/             # 默认输出目录（只有 fig1 / fig2 入库，其余图用命令本地生成）
├── lean/                # 数学层（Lean 4 + Mathlib）：骨架已编译通过，无 sorry
├── notes/               # 研究笔记：逻辑地位与不可判定性分析
├── papers/              # 收集的论文与配套代码，按来源分目录（如 zenodo-25077247/）
├── pyproject.toml
└── readme.md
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

# 记录点：总停时 / 峰值 / 停时的 record 序列，并与 OEIS 对照
uv run collatz records --hi 1000000
uv run collatz records --hi 1000000 --metric peak
uv run collatz records --hi 1000000 --metric stop --csv records.csv

# 图 3 / 图 4：停时分布直方图、Collatz 条纹（n × log10 峰值 的密度）
uv run collatz hist --hi 1000000
uv run collatz stripes --hi 1000000

# 加速映射与奇偶向量分析（--full 打印完整向量与加速轨迹）
uv run collatz accel 27

# 残类 mod 2^k 的停时统计（Terras 同余性 + 图 5）
uv run collatz residues

# 随机大数与反树（逆映射）
uv run collatz random --count 5 --digits 18 --seed 0
uv run collatz tree --limit 100000

# qx+1 变体：为什么 3x+1 特别
uv run collatz qx 13 --q 5
uv run collatz qx --q 5 --hi 100

# 测试：默认 xdist 并行，调试时加 -n 0 串行
uv run pytest
uv run pytest -n 0
```

命令一览：

| 命令 | 作用 |
| --- | --- |
| `stats n` | 单个种子的统计（总停时、峰值、停时、奇偶向量） |
| `peaks` | 图 1：区间峰值折线图（支持抽样 / 对数坐标） |
| `trajectory n` | 图 2：单个种子的完整轨迹 |
| `records` | 记录点（总停时 / 峰值 / 停时）并与 OEIS 对照 |
| `hist` | 图 3：停时分布直方图 |
| `stripes` | 图 4：Collatz 条纹（n × log10 峰值 的密度） |
| `accel n` | 加速映射、ν、奇偶向量与仿射形式 |
| `residues` | 残类 mod 2^k 的停时统计 + 图 5 |
| `random` | 随机大数抽样（总停时 / 峰值） |
| `tree` | 反树（逆映射）生成与核对 |
| `qx` | qx+1 变体：循环与疑似发散 |

| 选项 | 作用于 | 说明 |
| --- | --- | --- |
| `--lo` / `--hi` | peaks / qx | 种子区间（peaks 默认 1 / 50，qx 默认 1 / 100） |
| 位置参数 `n` / `-n` | trajectory / accel / qx | 起始种子（默认 27；qx 省略则扫描区间） |
| `--out` | peaks / trajectory / hist / stripes / residues | 输出文件；传目录则写入默认文件名；后缀决定格式（png/svg/pdf…） |
| `--dpi` | 出图的命令（peaks / trajectory / hist / stripes / residues） | 输出分辨率，默认 160 |
| `--ylim MIN,MAX` | peaks / trajectory | 纵轴范围；缺省按数据自动取整 |
| `--logy` | peaks / trajectory | 纵轴取对数（10 的整数次幂为刻度，带次级网格）；文件名加 `-logy` |
| `--logx` | peaks | 横轴取对数；与 `--logy` 同开即双对数，文件名加 `-logx` / `-loglog` |
| `--samples N` | peaks | 只算 N 个抽样种子；`--logx` 时按对数间隔取点，否则均匀间隔 |
| `--hi` | records / hist / stripes / residues / qx | 扫描 1~HI（records / hist / stripes 默认 1,000,000，residues 默认 20,000，qx 默认 100） |
| `--metric` | records / hist | records 可选 `total`/`peak`/`stop`，hist 可选 `total`/`stop`，默认都是 `total` |
| `--csv` | records / random / tree / qx | 把结果写成 CSV |
| `--full` | accel | 打印完整奇偶向量与加速轨迹 |
| `--bits` | residues | 最大模数 2^k 的 k（默认 20，上限 22） |
| `--count` / `--digits` / `--seed` | random | 样本数 / 十进制位数（默认 20 / 18）/ 随机种子（默认 0，便于复现） |
| `--limit` / `--depth` | tree | 反树节点上界（默认 100,000）/ 打印前几层（默认 8） |
| `--q` | qx | 乘子 q（默认 5） |
| `--max-steps` | qx | 判定"进入循环"的最大步数（默认 10,000） |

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

为什么默认是 4 而不是 `-n auto`：本机 16 核、61 个测试，每个 worker 都要导入一次
matplotlib，实测 `-n 4` 约 3.5 s、串行约 4.5 s、`-n auto` 约 4.2 s。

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

## 记录值

`collatz records` 扫描 1\~HI，输出**严格刷新历史最好成绩**的种子（record 序列），
并与 OEIS 的已知前缀逐项对照（数据离线收录在 `src/collatz/oeis.py`）：

| 指标 | 记录起点 | 记录值 | n ≤ 10^6 的结果 |
| --- | --- | --- | --- |
| 总停时 | [A006877](https://oeis.org/A006877) | [A006878](https://oeis.org/A006878) | 44 个记录点，前 44 项一致 |
| 峰值 | [A006884](https://oeis.org/A006884) | [A006885](https://oeis.org/A006885) | 25 个，前 25 项一致 |
| 停时 | [A060412](https://oeis.org/A060412) | [A217934](https://oeis.org/A217934) | 12 个，前 12 项一致 |

前几项：总停时记录 n = 1, 2, 3, 6, 7, 9, 18, 25, 27, 54, …（27 的 111 步就是著名的长轨迹）；
峰值记录 n = 1, 2, 3, 7, 15, 27, 255, …（峰值 9232 之后是 13120）；
停时记录 n = 1, 2, 3, 7, 27, 703, 10087, …。

`tests/test_records.py` 会拿 n ≤ 100000 的记录点与 OEIS 逐项比对；
这只说明实现与公开数据一致，不构成任何证明（记录序列本身也是猜想成立的经验证据）。

## 停时分布与条纹图

**图 3** `figures/fig3_stopping_total_1000000.png`：n = 1\~10^6 的总停时分布，
每个整数一步一柱。众数 95（约 1.2 万个种子），中位数 125，最大 524
（后者正是 837799，也是 n ≤ 10^6 的总停时记录）。分布是明显右偏的长尾，
而且柱高随奇偶交替起伏——步数本身带 parity 结构。

**图 4** `figures/fig4_peaks_stripes_1000000.png`：n × log10(峰值) 的二维密度热图，
颜色是落在该格里的种子个数（对数色标）。下方亮边是"峰值 ≈ n"的种子；中间密布的水平
条纹就是经典的 **Collatz 条纹**：不同 n 常汇入同一条 3x+1 上升链，峰值因此集中在若干条带上；
上方零散的点是峰值异常高的种子（记录值见上面的 `records`，n ≤ 10^6 共 25 个）。

## 加速映射与奇偶向量

`collatz accel n` 把奇偶向量、加速映射和仿射形式放在一起看：

- **奇偶向量** `p_i = a_i mod 2`，长度等于总停时；1 的个数是奇数步数（3x+1 的次数，
  OEIS A006667），0 的个数是折半次数（A006666）。
- **加速映射** `n ↦ (3n+1)/2^ν`（ν = v₂(3n+1)，即 3n+1 中因子 2 的个数）把"一次 3x+1
  加上紧跟的所有折半"压成一步。它只对奇数定义、输出仍是奇数，加速轨迹的步数恰好等于
  奇数步数。以 27 为例：ν(82) = 1，所以 27 ↦ 41；加速轨迹 41 步，而原轨迹 111 步
  = 41 奇数步 + 70 偶数步。
- **仿射形式**：前 k 步满足 `a_k · 2^den = 3^a · n + b`，其中 `(a, b, den)` 只由前 k 位
  奇偶性决定（`core.affine_state`，与 Lean 层 `Collatz.Parity.affState` 同一递推）。
  例如 27 走 8 步：`a_8 · 2^4 = 3^4 · 27 + 85`，即 142 · 16 = 2272。

实现见 `core.two_adic_val` / `core.accelerate` / `core.accelerated_trajectory` /
`core.parity_stats` / `core.affine_state`；测试对每个 k 校验仿射不变量。

## 残类 mod 2^k 的停时统计

`collatz residues` 做两件事：

1. **Terras 同余性的数值验证**：若 `a(n) = d`，则 `n + t·2^d` 的停时仍是 `d`
   （t = 1~3）。n ≤ 20000 的 9999 个奇数全部通过、0 反例。这不是证明，只是把
   Terras 1976 的经典结论当作回归检查。
2. **mod 2^k 奇残类的停时统计**：对 k = 4, 8, 12, 16, 20 取每个奇残类的代表元
   `r + 2^k`，统计停时的均值 / 最大值 / 累积分布。k 增大时累积分布迅速收敛
   （k ≥ 12 起几乎重合），而"a ≤ k 的占比"从 0.50 缓慢升到 0.89 —— 这正是
   "停时有界者的密度趋于 1、但收敛很慢"的数值影子。

图 5 `figures/fig5_residue_stopping_20.png` 画的是各 k 的累积分布。

注意：加速映射 `accelerate` 下的停时**不**满足这个同余性 —— A126241 用的是每步只
折半一次的"半加速"映射，和本项目完全加速的 `accelerate` 不是同一个映射。

## 随机大数与反树

**随机大数** `collatz random` 在 `10^(d-1) ~ 10^d` 里抽 `--count` 个奇数，逐个算总停时与峰值：

```bash
uv run collatz random --count 5 --digits 18 --seed 0
```

18 位数的轨迹只有几百步，峰值可以到 10^18 量级；`--seed` 固定后结果完全可复现。

**反树** `collatz tree` 从 1 出发沿逆映射 `T(n) = m` 反向 BFS：m 的逆像恒有 `2m`，
当 `m ≡ 4 (mod 6)` 时还有 `(m-1)/3`。只保留 ≤ limit 的节点，于是树上恰好是
"整条轨道都不超过 limit"的数，也就是 `peak(n) ≤ limit` 的那些 n，且节点深度等于总停时。
`--limit 100000` 时树有 39,706 个节点，这两个恒等式都用正向计算逐项核对过（都返回 True）。
如果猜想成立，这棵树就是整棵正整数树——现在它只是一个可验证的有限切片。

## qx+1 变体

`collatz qx` 把映射换成 `T_q(n) = n/2`（偶）、`q·n+1`（奇），看 q 变化时循环与发散如何变化：

```bash
uv run collatz qx 13 --q 5          # 单种子详情：轨迹 + 循环长度
uv run collatz qx --q 5 --hi 100    # 扫描区间，统计循环长度分布
uv run collatz qx --q 3 --hi 100    # 对照：q = 3 就是原版
```

n ≤ 100、`--max-steps 5000` 的实测：

| q | 结局 |
| --- | --- |
| 3 | 100 个全部进入 3-循环 `1 → 4 → 2 → 1` |
| 5 | 22 个进入 7-循环（`1 → 6 → 3 → 16 → 8 → 4 → 2 → 1`），18 个进入 10-循环（`13 → 66 → 33 → 166 → 83 → 416 → 208 → 104 → 52 → 26 → 13`），60 个 5000 步内不回来 |
| 7 | 19 个进入 4-循环（`1 → 8 → 4 → 2 → 1`），81 个不回来 |
| 9 | 100 个都不回来 |

原因可以粗略算：奇数步之后平均折半两次，于是平均乘子是 `q / 4`。
q = 3 时 `3/4 < 1`（整体收缩），q ≥ 5 时 `q/4 > 1`（整体增长）——
q = 3 恰好是"平均收缩"里最小的非平凡整数，这大概是它可能（猜想）全部落到 1 的原因；
一换成 5，立刻多出别的循环，换成 7/9 连循环都很难回来。

注意：表里的"不回来"只是 max_steps 内没进入循环，是数值观察，不是发散证明。

## 研究资料

- `notes/undecidability.md`：3x+1 与停机问题 / 不可判定性的逻辑分析：固定映射的算法
  不可判定性与猜想为真不相容；广义 Collatz 的 Π⁰₂-完全性；计算等价性 / 不可约性能否
  用作证明的讨论；以及「ZFC 可能证不出 C、需要新公理」这一元猜想的记录与检验路线。
- `papers/arxiv-1909.03562/`：Terence Tao, *Almost all orbits of the Collatz map attain
  almost bounded values*（arXiv:1909.03562v7；期刊版 *Forum Math. Pi* 10 (2022), e12）
  的 PDF 与元数据 README。
- `papers/zenodo-25077247/`：预印本《FR (Function-of-R) Decoupling-by-Bisection Framework》
  （Zenodo，DOI [10.5281/zenodo.25077247](https://doi.org/10.5281/zenodo.25077247)）的中英文 PDF、
  配套 `collatz.c` 与 `FR_Collatz.lean`。这是框架性预印本，本身不证明 Collatz 猜想，
  详见该目录的 README。

## 下一步可玩

上一批六条已全部完成（`records` / `hist` / `stripes` / `accel` / `residues` /
`random` + `tree`，形式化见 `lean/README.md`）。下一批候选：

- **反树分层可视化**：把 `collatz tree` 的节点按深度画出来（每层节点数、前几层的分支骨架），
  看 `2m` 与 `(m-1)/3` 两条分支的生长；可与 OEIS A127824 的轨迹行对照。
- **Tao「几乎有界」的形式化**（Lean）：Tao 2019 的几乎有界性是目前最强的部分结果之一。
  阶段 0 已完成：引入 Mathlib，精确陈述 Theorem 1.1/1.2
  （`lean/Collatz/AlmostBounded/Statement.lean`）；下一步拆分论文引理。
- **Q = 0 状态的结构分析**（Lean）：FR 表示里 `Q = 0` 等价于轨道退化为普通 T，
  这正是论文留给 concavity 猜想的缺口，看能否独立排除一部分（方向 ②）。
- **停时的渐近密度**：固定 k，统计 `a(n) = k` 的密度随 k 的衰减，和 Terras 的密度结论对照，
  配合 `residues` 的收敛曲线看速度。
- **qx+1 变体**：把 T 推广到 `5x+1` / `7x+1`，比较非平凡循环（5x+1 就有）与主问题的差别，
  理解"为什么 3x+1 特别难" — ✅ 已完成（`collatz qx`）
- **更大区间的吞吐**：用 C 内核分段扫到 10^11~10^12，报告吞吐与记录值，
  和 Barina / Oliveira e Silva 的公开结果对照。
- **势函数探索**：定义 `log2(n)` 与奇偶步数加权和之类的势函数，画它沿长轨迹的变化，
  为 `Divergence.lean` / Lyapunov 方向攒经验。
