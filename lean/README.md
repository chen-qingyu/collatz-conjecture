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
    └── Parity.lean     # 奇偶向量、mod 2^k 的仿射结构
```

## 目标（由易到难）

1. 定义 `T : ℕ → ℕ`，证明 `T n ≤ 3n+1`、`n > 1 → T n ≠ n` 之类的初等性质。
2. 定义 `a_k`，证明轨道在 `n = 1` 时进入 `1 → 4 → 2 → 1` 循环。
3. 形式化"总停时"与"停时"（首次降到 n 以下），证明两者的基本关系。
4. 证明一些经典初等结论：例如 `n ≡ 3 (mod 4)` 时 `T²(n)` 的显式形式；奇偶向量决定
   前 k 步的仿射表达式。
5. 长期：若想做"验证到 N"这类结论，用 `native_decide` / 编译期计算处理有限区间，
   而不是试图形式化整个猜想（猜想本身仍未解决）。
