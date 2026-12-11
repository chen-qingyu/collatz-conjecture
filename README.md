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
│   ├── plots.py         # 图 1 / 图 2 的绘制与保存
│   └── __main__.py      # 命令行入口
├── tests/
│   ├── test_core.py     # 数学性质与已知数值
│   └── test_plots.py    # 出图冒烟测试
├── figures/             # 运行后生成的 PNG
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
# 打印某个种子的统计（默认 n = 27）
python -m collatz stats 27

# 重新生成两张图到 figures/
python -m collatz figures

# 跑测试
python -m unittest discover -s tests -v
```

## 两张图

**图 1** `figures/fig1_peaks_1-50.png`：n = 1~50 的序列峰值 `max_k a_k`。
最大峰值 9232，出现在 n = 27 / 31 / 41 / 47（这几条轨迹在 9232 附近汇合）。

**图 2** `figures/fig2_trajectory_27.png`：n = 27 从 a_0 落到 a_111 = 1 的完整轨迹。
共 111 步，全程峰值 9232，出现在 k = 77；第 96 步首次降到 27 以下。

两图纵轴统一为 0~10000、刻度 2000，方便直接对照同一高度。

## 下一步可玩

- 记录值：总停时 / 峰值 / 停时的 record 序列，对比 OEIS 上的已知数据
- 停时分布直方图、n 到 10^6 的峰值热图（经典"Collatz 条纹"）
- 加速映射 `n ↦ (3n+1)/2^ν` 与奇偶向量（parity vector）分析
- 残类 mod 2^k 上的停时统计
- 随机大数 / 反树（逆映射）生成轨迹
- 形式化：见 `lean/README.md`
