# Lean 层（待开工）

Lean 4 尚未安装。这里先记下规划，等环境就绪后再落代码；未编译过的 Lean 源码不提交。

## 安装

```bash
# elan 管理工具链
# 参见 https://leanprover-community.github.io/get_started.html
elan toolchain install leanprover/lean4:stable
lake --version
```

## 计划的模块

```
lean/
├── lakefile.toml
├── lean-toolchain
└── Collatz/
    ├── Basic.lean      # T 的定义、T 的奇偶分支性质
    ├── Orbit.lean      # 迭代 a_k = T^k(n)、轨道
    ├── Stopping.lean   # 停时 / 总停时定义与基本引理
    ├── Parity.lean     # 奇偶向量、mod 2^k 的仿射结构
    ├── Cycle.lean      # 非平凡循环的排除路线
    └── Divergence.lean # 发散情形的势函数与极限论证
```

## 目标

长期目标：**认真尝试推进、乃至解决 Collatz 猜想本身**。

有限区间的机器验证（`native_decide`、编译期计算）只是辅助手段：它能给出回归检查、
排除小范围反例、为猜想提供经验证据，但不能替代对一般 `n` 的论证，所以不作为终点。

分阶段推进：

1. **基础设施**：定义 `T : ℕ → ℕ`、迭代 `a_k = T^k n`、轨道、停时 / 总停时；
   证明初等性质（`T n ≤ 3n+1`、`n > 1 → T n ≠ n`、`n = 1` 落入 `1 → 4 → 2 → 1` 环等）。
2. **结构引理**：奇偶向量决定前 k 步的仿射表达式（形如 `a_k = (3^a·n + b)/2^k`）；
   `n ≡ 3 (mod 4)` 等残类下的显式化简；加速映射 `n ↦ (3n+1)/2^ν` 的性质。
3. **复现与检验文献**：对照 `papers/zenodo-25077247/FR_Collatz.lean` 里的 8 条 `axiom`，
   逐条判断哪些能真正证明、哪些只是占位；Tao 的"几乎有界"等结果若超出当前能力，
   先形式化其陈述与可证片段。
4. **主攻方向**：非平凡循环的排除、发散的排除、停时的密度与分布估计、Lyapunov 型势函数。
5. **长期**：把可证的部分一步步推进，逼近猜想；"验证到 N"只作为 sanity check。
