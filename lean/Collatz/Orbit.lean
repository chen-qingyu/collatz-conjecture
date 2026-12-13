/-
  第一阶段：迭代 `a_k = T^[k] n` 与轨道。

  注：本版 Lean（4.36）已移除 `Function.iterate` 与 `f^[n]` 记号，
  故这里直接以结构递归定义轨道；`Nat.repeat` 提供了等价的通用迭代器。
-/
import Std
import Collatz.Basic

namespace Collatz

/-- 轨道：`orbit n k = a_k`，即 T 迭代 k 次作用于 n。 -/
def orbit (n : Nat) : Nat → Nat
  | 0 => n
  | k + 1 => T (orbit n k)

@[simp] theorem orbit_zero (n : Nat) : orbit n 0 = n := rfl

@[simp] theorem orbit_succ (n k : Nat) : orbit n (k + 1) = T (orbit n k) := rfl

theorem orbit_one (n : Nat) : orbit n 1 = T n := rfl

/-- 轨道的时间可加性：`a_{i+j} = T^[j] a_i`。 -/
theorem orbit_add (n a b : Nat) : orbit n (a + b) = orbit (orbit n a) b := by
  induction b with
  | zero => rfl
  | succ b ih =>
    rw [Nat.add_succ, orbit_succ, orbit_succ, ih]

/-- 正整数出发的轨道始终为正。 -/
theorem orbit_pos {n : Nat} (hn : 0 < n) (k : Nat) : 0 < orbit n k := by
  induction k with
  | zero => simpa using hn
  | succ k ih =>
    rw [orbit_succ]
    exact T_pos ih

/-- 连续 d 次折半：只要 `2^d ∣ m`，`orbit m d = m / 2^d`。 -/
theorem orbit_div_pow_two (m d : Nat) (h : 2 ^ d ∣ m) : orbit m d = m / 2 ^ d := by
  induction d generalizing m with
  | zero => simp
  | succ d ih =>
    obtain ⟨t, ht⟩ := h
    have hmul : m = 2 * (2 ^ d * t) := by
      rw [ht, Nat.pow_succ]
      rw [Nat.mul_assoc, Nat.mul_left_comm]
    have hmod : m % 2 = 0 := by
      rw [hmul]
      exact Nat.mod_eq_zero_of_dvd ⟨2 ^ d * t, rfl⟩
    have hm2 : T m = 2 ^ d * t := by
      have hT := T_even hmod
      rw [hT, hmul]
      exact Nat.mul_div_right (2 ^ d * t) (by decide : 0 < 2)
    have horbit : orbit m (d + 1) = orbit (T m) d := by
      rw [show d + 1 = 1 + d from by omega, orbit_add, orbit_one]
    rw [horbit, ih (T m) ⟨t, hm2⟩, hm2, Nat.mul_div_right t (Nat.two_pow_pos d)]
    rw [ht, Nat.mul_div_right t (Nat.two_pow_pos (d + 1))]

/-- Collatz 猜想（全称形式）：每个正整数最终都命中 1。 -/
def CollatzConjecture : Prop := ∀ n : Nat, 0 < n → ∃ k : Nat, orbit n k = 1

end Collatz
