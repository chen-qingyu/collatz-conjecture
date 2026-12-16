/-
  阶段 0：Tao (2019/2022)「几乎所有 Collatz 轨道达到几乎有界值」的精确陈述。

  本文件只定义定理陈述，不包含证明。记号对照论文（arXiv:1909.03562v7）：
    Col(N) = 3N+1（N 奇），N/2（N 偶）  —— 即 `Collatz.T`
    Col_min(N) = inf_n Col^n(N)          —— `colMin`
    Syr(N) = (3N+1) / 2^ν₂(3N+1)         —— `syr`（对奇数 N 等于 `Collatz.accelerate`）
    Syr_min(N) = min_n Syr^n(N)          —— `syrMin`
    「almost all」：对数密度意义下，见 `almostAll` / `almostAllOdd`。
-/
module

public import Mathlib
public import Collatz.Orbit
public import Collatz.Parity

@[expose] public section

open scoped BigOperators Topology

namespace Collatz

/-- 论文中的 Syracuse 映射：奇数 `N` 映到 `(3N+1) / 2^{ν₂(3N+1)}`，即 `3N+1` 的最大奇因子。
本定义对所有自然数展开；定理陈述只在奇数 `N` 上使用。 -/
def syr (N : Nat) : Nat := accelerate N

/-- Syracuse 映射的轨道：`syrOrbit N k = Syr^k(N)`。 -/
def syrOrbit (N : Nat) : Nat → Nat
  | 0 => N
  | k + 1 => syr (syrOrbit N k)

/-- `Col_min(N)`：Collatz 轨道的最小元素。 -/
noncomputable def colMin (N : Nat) : Nat :=
  sInf (Set.range (orbit N))

/-- `Syr_min(N)`：Syracuse 轨道的最小元素。 -/
noncomputable def syrMin (N : Nat) : Nat :=
  sInf (Set.range (syrOrbit N))

/-- 对数密度的性质：在集合 `S` 中，几乎所有的 `N` 满足 `P`。
用有限和 `∑_{1≤n≤N, n∈S} 1/n` 定义；`N → ∞` 时 `P` 在 `S` 中的对数密度趋于 1。
这里取自然数序列极限，与论文中 `x → ∞` 的极限等价。 -/
noncomputable def almostAllIn (S : Set Nat) (P : Nat → Prop) : Prop := by
  classical
  exact Filter.Tendsto
    (fun N : Nat =>
      (∑ n ∈ Finset.Icc 1 N, if n ∈ S ∧ P n then (1 : ℝ) / n else 0) /
      (∑ n ∈ Finset.Icc 1 N, if n ∈ S then (1 : ℝ) / n else 0))
    Filter.atTop (𝓝 (1 : ℝ))

/-- 对所有正整数 `N`（对数密度意义）。 -/
noncomputable def almostAll (P : Nat → Prop) : Prop :=
  almostAllIn {n : Nat | 0 < n} P

/-- 对奇数 `N`（对数密度意义）。 -/
noncomputable def almostAllOdd (P : Nat → Prop) : Prop :=
  almostAllIn {n : Nat | n % 2 = 1} P

/-- Tao 定理的精确陈述（arXiv:1909.03562v7, Theorem 1.1）：
对任意趋于无穷的 `f : ℕ₊ → ℝ`，几乎所有正整数 `N` 都满足
`Col_min(N) < f(N)`。 -/
def CollatzAlmostBounded : Prop :=
  ∀ f : Nat → ℝ,
    Filter.Tendsto f Filter.atTop Filter.atTop →
      almostAll (fun N : Nat => (colMin N : ℝ) < f N)

/-- Tao 定理的 Syracuse 版本（Theorem 1.2）：
对任意沿奇数趋于无穷的 `f`，几乎所有奇数 `N` 都满足
`Syr_min(N) < f(N)`；极限条件按奇数子列 `f(2k+1) → ∞` 表述。 -/
def SyracuseAlmostBounded : Prop :=
  ∀ f : Nat → ℝ,
    Filter.Tendsto (fun k : Nat => f (2 * k + 1)) Filter.atTop Filter.atTop →
      almostAllOdd (fun N : Nat => (syrMin N : ℝ) < f N)

end Collatz
