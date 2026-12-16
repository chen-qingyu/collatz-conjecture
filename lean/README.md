# Lean 层

Lean 4 已装好，骨架编译通过（无 `sorry`）。已引入 Mathlib v4.37.0（`lakefile.toml` 声明，
`lake-manifest.json` 锁定），全部模块采用 Lean 4.37 的 `module` 语法。

## 环境

```bash
# elan 管理工具链；本机已装到 v4.37.0（lean-toolchain 已锁定该版本）
elan toolchain install leanprover/lean4:stable
lake --version
lake update          # 按 lakefile.toml 解析依赖（首次会拉取 Mathlib）
lake exe cache get   # 下载 Mathlib 预编译缓存（9211 个文件）
```

第一次构建后 `lean/.lake/` 已加入 `.gitignore`，编译产物不入库；`lake-manifest.json` 入库，
用于锁定 Mathlib 的 commit。

## 构建与检查

```bash
cd lean
lake build                       # 构建全部模块
lake env lean Collatz/Basic.lean # 单文件类型检查（快，改一个文件时用）
```

全部模块使用 `module` / `public import` 语法；构建应当零 error、零 warning。
核心模块直接复用 Mathlib 的 `Function.iterate`、`Nat.find`、`padicValNat` 与鸽笼定理。

## 当前模块

| 文件 | 内容 | 状态 |
| --- | --- | --- |
| `Collatz/Basic.lean` | `T` 的定义、奇偶分支形式；`T n ≤ 3n+1`、`T_pos`、`T n ≠ n (n>1)`、不动点只有 0 | ✅ 已证 |
| `Collatz/Orbit.lean` | 轨道 `orbit n k`（Mathlib `Function.iterate`）、`orbit_add`（时间可加）、`orbit_pos`、`orbit_div_pow_two`；`CollatzConjecture` 的陈述 | ✅ 已证 |
| `Collatz/Stopping.lean` | `HasTotalStopping` / `totalStopping`、`Drops` / `stoppingTime`（Mathlib `Nat.find`） | ✅ 已证 |
| `Collatz/Parity.lean` | 奇偶向量、`twoAdicVal`（Mathlib `padicValNat`；`2^v ∣ n` 且 `2^(v+1) ∤ n`）、`accelerate` 及压缩性质 `accelerate_orbit`、仿射形式 `affState_spec` / `AffineForm` | ✅ 已证 |
| `Collatz/Cycle.lean` | `IsCycle`、`HasNontrivialCycle`；1 的 3-循环、0 的不动点、一步循环必为 0 | ✅ 已证 |
| `Collatz/Divergence.lean` | `Diverges`、`Bounded`、`AvoidsOne`；发散 ⇔ 无界 | ✅ 已证 |
| `Collatz/Frac.lean` | 交叉相乘的分数比较：严格序 / 相等的不相容性、自反、传递（论文 6 条 `frac_*` axiom） | ✅ 已证 |
| `Collatz/FR.lean` | FR 框架：`decomp` / `init` / `step`、与 `T` 的相容性 `equivalence`、迭代 `iter` 及其可加性与相容性、状态重复 ⇒ 循环、循环提升回 `T` | ✅ 已证 |
| `Collatz/FRTheorem.lean` | 分数单调性（三种分支）、单步不增、严格下降、循环全等、`no_non_trivial_cycle`（论文主定理） | ✅ 已证 |
| `Collatz/Pigeonhole.lean` | Mathlib 鸽笼、有界序列必重复、有界轨道必成环、论文 `pigeonhole` axiom 的证明 | ✅ 已证 |
| `Collatz/AlmostBounded/Statement.lean` | Tao 2019/2022 两条主定理的陈述：`syr`、`syrMin`、`colMin`、`almostAll(Odd)`；`CollatzAlmostBounded` / `SyracuseAlmostBounded` | ✅ 已陈述（`Prop` 定义，无证明） |

`Collatz.lean` 是总入口，import 全部模块。

## 第三阶段：FR 论文 8 条 `axiom` 甄别

对照 `papers/zenodo-25077247/FR_Collatz.lean`：

| axiom | 结论 |
| --- | --- |
| `frac_lt_not_eq` | ✅ 可证，见 `Collatz/Frac.lean` |
| `frac_eq_refl` | ✅ 可证 |
| `frac_trans_eq_eq` | ✅ 可证，只需 `r2 > 0` |
| `frac_trans_lt` | ✅ 可证，只需 `r1 > 0`、`r3 > 0` |
| `frac_trans_lt_eq` | ✅ 可证，只需 `r3 > 0` |
| `frac_trans_eq_lt` | ✅ 可证，只需 `r1 > 0` |
| `step_R_pos` | ✅ 可证：由 `stepRaw` 定义直接算出；论文自己的 `fr_step_valid` 已覆盖它，属于冗余 axiom |
| `pigeonhole` | ✅ 可证，见 `Collatz/Pigeonhole.lean`：`decomp` 本身已给出 `Q, R ≤ n`，状态落在有限集里，鸽笼即可 |

即 **8 条全部可证**：6 条是纯算术占位，1 条与论文已证引理重复，`pigeonhole` 则是
被 `decomp` 的界自动满足的有限鸽笼。所以论文里没有任何真正的公理假设。

FR 框架（`Collatz/FR.lean`）与论文主定理（`Collatz/FRTheorem.lean`）也都已移植：
`decomp` 的保持性 `equivalence`、迭代相容 `iter_equiv`、循环抽取，
以及 `stepRaw_nonincreasing` → `chain_all_eq` → `no_non_trivial_cycle`
这条完整论证链；`pigeonhole` 也已在 `Collatz/Pigeonhole.lean` 中证明。

## 文档

- 语言参考（对应 4.37.0）：<https://lean-lang.org/doc/reference/latest/>
- 发布说明：<https://lean-lang.org/doc/reference/latest/releases/v4.37.0/>
- 学习资料入口：<https://lean-lang.org/learn/>

## 计划

长期目标：**认真尝试推进、乃至解决 Collatz 猜想本身**。

有限区间的机器验证（`native_decide`、编译期计算）只是辅助手段：它能给出回归检查、
排除小范围反例、为猜想提供经验证据，但不能替代对一般 `n` 的论证，所以不作为终点。

1. **基础设施** ✅：`T`、迭代 `a_k`、轨道、停时 / 总停时；初等性质（`T n ≤ 3n+1`、
   `n > 1 → T n ≠ n`、`n = 1` 落入 `1 → 4 → 2 → 1` 环等）——已完成，见上表。
2. **结构引理**（进行中）：奇偶向量决定前 k 步的仿射表达式
   `a_k · 2^k = 3^a · n + b`（`a` 为奇数步数、`b` 只依赖奇偶向量）——已证，见
   `affState_spec` / `affineForm_parityVector`；`twoAdicVal` 的规范性质与加速映射的
   压缩性质 `accelerate_orbit` 也已证。**待做**：`n ≡ 3 (mod 4)` 等残类下的显式化简、
   加速映射的更多性质（如奇数输入下 `accelerate` 的奇偶性、`accelerate` 的迭代）。
3. **复现与检验文献** ✅：8 条 `axiom` 全部证成定理，FR 框架与主定理
   `no_non_trivial_cycle` 均已在 Lean 4.37 下复现。Tao 的「几乎有界」阶段 0 已完成：
   Mathlib v4.37.0 + 两条主定理的精确陈述（`Collatz/AlmostBounded/Statement.lean`）；
   **下一步**：拆分论文引理，先做确定性归约与概率/分析基础。
4. **主攻方向**：非平凡循环的排除、发散的排除、停时的密度与分布估计、Lyapunov 型势函数。
5. **长期**：把可证的部分一步步推进，逼近猜想；"验证到 N"只作为 sanity check。

## 暂记的方向

- ① 形式化 Tao "几乎有界"（almost bounded）：阶段 0（陈述）已完成；
  下一步是论文引理与概率/分析基础。
- ② 分析 `Q = 0` 状态的结构，看能否独立排除（论文把它留给了 concavity 猜想）。
