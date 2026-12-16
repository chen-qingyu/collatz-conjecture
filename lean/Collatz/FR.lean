/-
  FR（Function-of-R）框架的 Lean 移植。

  论文 `papers/zenodo-25077247/FR_Collatz.lean` 把 n 按 `n = 2Q + R`（R 为正）作分解，
  一步 FR 变换保持分解形式并与 `T` 一步相容。本文件移植其核心：

  * 分解 `decomp`、初始状态 `init`、一步 `step`；
  * 一步与 `T` 的相容性 `equivalence`（论文的 `fr_equivalence`）；
  * 迭代及其时间可加性、合法性保持、迭代相容性；
  * 状态重复 ⇒ 存在正步数循环；循环可提升回 `T` 的循环。

  论文 8 条 `axiom` 的甄别见 `Collatz/Frac.lean`、`Collatz/Pigeonhole.lean`
  与 `lean/README.md`：8 条全部可证。
-/
module

public import Std
public import Collatz.Basic
public import Collatz.Orbit

@[expose] public section

namespace Collatz
namespace FR

/-- FR 状态：把 n 写成 `2Q + R`，R 始终为正。 -/
structure State where
  Q : Nat
  R : Nat

/-- 状态合法：`R > 0`。 -/
def valid (s : State) : Prop := 0 < s.R

/-- FR 一步（论文的 `fr_step_raw`）：R 为奇数时 `3Q, 3R+1`；
否则按 Q 的奇偶决定是否给 R 补一。 -/
def stepRaw (Q R : Nat) : State :=
  if R % 2 = 1 then
    { Q := 3 * Q, R := 3 * R + 1 }
  else if Q % 2 = 0 then
    { Q := Q / 2, R := R / 2 }
  else
    { Q := (Q - 1) / 2, R := R / 2 + 1 }

/-- 状态上的 FR 一步。 -/
def step (s : State) : State := stepRaw s.Q s.R

/-- 分解：`n = 2Q + R` 且 `R > 0`（论文的 `fr_decomp`）。 -/
def decomp (n : Nat) (s : State) : Prop := n = 2 * s.Q + s.R ∧ valid s

/-- 初始状态：奇数 n 写成 `2·((n-1)/2) + 1`（论文的 `fr_init`）。 -/
def init (n : Nat) : State := { Q := (n - 1) / 2, R := 1 }

/-- 论文的 `step_R_pos`：`R > 0` 在一步之后保持。 -/
theorem stepRaw_R_pos (Q R : Nat) (hR : 0 < R) : 0 < (stepRaw Q R).R := by
  unfold stepRaw
  by_cases hR1 : R % 2 = 1
  · rw [ite_eq_left hR1]
    show 0 < 3 * R + 1
    omega
  · rw [ite_eq_right hR1]
    have hR0 : R % 2 = 0 := by
      rcases Nat.mod_two_eq_zero_or_one R with h | h
      · exact h
      · exact absurd h hR1
    have hR2 : 2 ≤ R := by omega
    by_cases hQ0 : Q % 2 = 0
    · rw [ite_eq_left hQ0]
      show 0 < R / 2
      omega
    · rw [ite_eq_right hQ0]
      show 0 < R / 2 + 1
      omega

/-- 合法性在一步之后保持（论文的 `fr_step_valid`）。 -/
theorem step_valid (s : State) (h : valid s) : valid (step s) :=
  stepRaw_R_pos s.Q s.R h

/-- 初始状态确实分解 n（奇数 n）。 -/
theorem init_decomp {n : Nat} (hn : n % 2 = 1) : decomp n (init n) := by
  constructor
  · simp only [init]
    omega
  · exact Nat.zero_lt_one

/-- **核心不变量**（论文的 `fr_equivalence`）：FR 一步与 `T` 一步相容。 -/
theorem equivalence (n : Nat) (s : State) (h : decomp n s) :
    decomp (T n) (step s) := by
  rcases h with ⟨h_eq, h_valid⟩
  have hR : 0 < s.R := h_valid
  by_cases hRodd : s.R % 2 = 1
  · rw [step, stepRaw, ite_eq_left hRodd]
    have h_n_odd : n % 2 = 1 := by rw [h_eq]; omega
    have hT : T n = 3 * n + 1 := T_odd (by omega)
    rw [hT]
    dsimp only [decomp, valid]
    constructor
    · show 3 * n + 1 = 2 * (3 * s.Q) + (3 * s.R + 1)
      rw [h_eq]
      omega
    · show 0 < 3 * s.R + 1
      omega
  · rw [step, stepRaw, ite_eq_right hRodd]
    have hR0 : s.R % 2 = 0 := by
      rcases Nat.mod_two_eq_zero_or_one s.R with h | h
      · exact h
      · exact absurd h hRodd
    by_cases hQ0 : s.Q % 2 = 0
    · rw [ite_eq_left hQ0]
      have h_n_even : n % 2 = 0 := by rw [h_eq]; omega
      have hT : T n = n / 2 := T_even h_n_even
      rw [hT]
      dsimp only [decomp, valid]
      constructor
      · show n / 2 = 2 * (s.Q / 2) + (s.R / 2)
        rw [h_eq]
        omega
      · show 0 < s.R / 2
        omega
    · rw [ite_eq_right hQ0]
      have h_n_even : n % 2 = 0 := by rw [h_eq]; omega
      have hT : T n = n / 2 := T_even h_n_even
      rw [hT]
      dsimp only [decomp, valid]
      constructor
      · show n / 2 = 2 * ((s.Q - 1) / 2) + (s.R / 2 + 1)
        rw [h_eq]
        omega
      · show 0 < s.R / 2 + 1
        omega

/-! ## 迭代 -/

/-- FR 迭代：`iter s k` 为走 k 步后的状态。 -/
def iter (s : State) : Nat → State
  | 0 => s
  | k + 1 => step (iter s k)

@[simp] theorem iter_zero (s : State) : iter s 0 = s := rfl

@[simp] theorem iter_succ (s : State) (k : Nat) : iter s (k + 1) = step (iter s k) := rfl

/-- 迭代的时间可加性。 -/
theorem iter_add (s : State) (a b : Nat) : iter s (a + b) = iter (iter s a) b := by
  induction b with
  | zero => rfl
  | succ b ih =>
    rw [Nat.add_succ, iter_succ, iter_succ, ih]

/-- 合法性在任意多步之后保持。 -/
theorem iter_valid (s : State) (h : valid s) (k : Nat) : valid (iter s k) := by
  induction k with
  | zero => simpa using h
  | succ k ih =>
    rw [iter_succ]
    exact step_valid (iter s k) ih

/-- 状态对应的整数 `2Q + R`（论文的 `n_of`）。 -/
def nOf (s : State) : Nat := 2 * s.Q + s.R

theorem nOf_eq {n : Nat} {s : State} (h : decomp n s) : nOf s = n := by
  rcases h with ⟨h_eq, _⟩
  show 2 * s.Q + s.R = n
  omega

/-- 迭代相容性：走 k 步的状态恰好分解 `orbit n k`。 -/
theorem iter_equiv (n : Nat) (s : State) (h : decomp n s) (k : Nat) :
    decomp (orbit n k) (iter s k) := by
  induction k with
  | zero => simpa using h
  | succ k ih =>
    rw [orbit_succ, iter_succ]
    exact equivalence (orbit n k) (iter s k) ih

theorem orbit_eq_nOf (n : Nat) (s : State) (h : decomp n s) (k : Nat) :
    orbit n k = nOf (iter s k) :=
  (nOf_eq (iter_equiv n s h k)).symm

/-! ## 循环抽取 -/

/-- 状态重复 ⇒ 存在正的循环步数。 -/
theorem repeat_implies_cycle (s : State) {k m : Nat} (hkm : k < m)
    (heq : iter s k = iter s m) :
    ∃ t, 0 < t ∧ iter (iter s k) t = iter s k := by
  refine ⟨m - k, by omega, ?_⟩
  have hsum : k + (m - k) = m := by omega
  have hadd : iter s (k + (m - k)) = iter (iter s k) (m - k) := iter_add s k (m - k)
  rw [hsum, ← heq] at hadd
  exact hadd.symm

/-- 状态循环可提升为 `T` 的循环（论文的 `fr_cycle_implies_collatz_cycle`）。 -/
theorem cycle_orbit (n : Nat) (s : State) (h : decomp n s) {t : Nat} (_ht : 0 < t)
    (hcycle : iter s t = s) : orbit n t = n := by
  have h1 : orbit n t = nOf (iter s t) := orbit_eq_nOf n s h t
  rw [hcycle] at h1
  have h2 : nOf s = n := nOf_eq h
  rw [h2] at h1
  exact h1

end FR
end Collatz
