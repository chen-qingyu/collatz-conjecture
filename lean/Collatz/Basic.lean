/-
  第一阶段：Collatz 映射 T 的定义与初等性质。

  记号与仓库根 README 一致：
    T n = n / 2      （n 为偶数）
    T n = 3 * n + 1  （n 为奇数）
    a_k = T 迭代 k 次作用于 n（见 `Collatz.Orbit`）
-/
module

public import Std

@[expose] public section

namespace Collatz

/-- Collatz 映射：偶数折半，奇数乘 3 加 1。 -/
def T (n : Nat) : Nat :=
  if n % 2 = 0 then n / 2 else 3 * n + 1

/-! ## 基本求值 -/

@[simp] theorem T_zero : T 0 = 0 := by decide

@[simp] theorem T_one : T 1 = 4 := by decide

@[simp] theorem T_two : T 2 = 1 := by decide

@[simp] theorem T_four : T 4 = 2 := by decide

/-- 1 → 4 → 2 → 1：连续三步回到 1。 -/
theorem T_three_step_one : T (T (T 1)) = 1 := by decide

/-! ## 两个分支的显式形式 -/

theorem T_even {n : Nat} (h : n % 2 = 0) : T n = n / 2 := by
  simp [T, h]

theorem T_odd {n : Nat} (h : n % 2 ≠ 0) : T n = 3 * n + 1 := by
  simp [T, h]

/-! ## 初等性质 -/

/-- 一步增长的上界：`T n ≤ 3n + 1`。 -/
theorem T_le (n : Nat) : T n ≤ 3 * n + 1 := by
  unfold T
  split <;> omega

/-- 正整数在一步之后仍是正整数。 -/
theorem T_pos {n : Nat} (hn : 0 < n) : 0 < T n := by
  unfold T
  split <;> omega

/-- 大于 1 的数一步之后不会停留在原地。 -/
theorem T_ne_self {n : Nat} (hn : 1 < n) : T n ≠ n := by
  intro h
  unfold T at h
  split at h <;> omega

/-- 不动点只有 0。 -/
theorem T_eq_self_iff (n : Nat) : T n = n ↔ n = 0 := by
  constructor
  · intro h
    by_cases hn : n = 0
    · exact hn
    · rcases Nat.lt_or_ge 1 n with h1 | h1
      · exact absurd h (T_ne_self h1)
      · have hn1 : n = 1 := by omega
        subst hn1
        exact absurd h (by decide)
  · intro hn
    subst hn
    exact T_zero

end Collatz
