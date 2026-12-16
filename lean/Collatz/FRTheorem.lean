/-
  FR 论文主定理：在循环上所有状态 `Q > 0` 时，非平凡循环不存在。

  这一段对应论文 `FR_Collatz.lean` 第 7–15 节：单步的分数比较（三种分支）、
  序列上的不增性、一旦严格下降则此后恒低于起点、循环中每步必须保持分数、
  以及由此导出的 `Q` 严格递减链与矛盾。

  依赖 `Collatz/Frac.lean` 中已证的传递性（论文里这些是 axiom）；
  论文的 `pigeonhole` 也已在 `Collatz/Pigeonhole.lean` 中证成定理。
-/
module

public import Std
public import Collatz.FR
public import Collatz.Frac

@[expose] public section

namespace Collatz
namespace FR

/-- 状态之间的分数严格序：`s` 的分数小于 `t` 的分数。 -/
def stateLt (s t : State) : Prop := fracLt s.Q s.R t.Q t.R

/-- 状态之间的分数相等。 -/
def stateEq (s t : State) : Prop := fracEq s.Q s.R t.Q t.R

/-- 偶数写成两倍。 -/
theorem even_has_double {n : Nat} (h : n % 2 = 0) : ∃ k, n = 2 * k :=
  ⟨n / 2, by omega⟩

/-- `R` 为奇数的一步：分数严格下降（Q > 0）。 -/
theorem stepRaw_fracLt_of_R_odd {Q R : Nat} (hQ : 0 < Q) (hR1 : R % 2 = 1) :
    fracLt (stepRaw Q R).Q (stepRaw Q R).R Q R := by
  unfold fracLt stepRaw
  rw [ite_eq_left hR1]
  show 3 * Q * R < Q * (3 * R + 1)
  have h : Q * (3 * R + 1) = 3 * Q * R + Q := by
    rw [Nat.mul_add, Nat.mul_one]
    rw [Nat.mul_left_comm]
    rw [← Nat.mul_assoc]
  rw [h]
  exact Nat.lt_add_of_pos_right hQ

/-- `R`、`Q` 都偶的一步：分数不变。 -/
theorem stepRaw_fracEq_of_R_even_Q_even {Q R : Nat} (hR0 : R % 2 = 0)
    (hQ0 : Q % 2 = 0) : fracEq (stepRaw Q R).Q (stepRaw Q R).R Q R := by
  obtain ⟨a, rfl⟩ := even_has_double hQ0
  obtain ⟨b, rfl⟩ := even_has_double hR0
  unfold fracEq stepRaw
  rw [ite_eq_right (by omega : ¬ (2 * b) % 2 = 1)]
  rw [ite_eq_left (by omega : (2 * a) % 2 = 0)]
  show (2 * a) / 2 * (2 * b) = 2 * a * ((2 * b) / 2)
  rw [Nat.mul_div_right a (by decide : 0 < 2), Nat.mul_div_right b (by decide : 0 < 2)]
  show a * (2 * b) = 2 * a * b
  rw [Nat.mul_comm a (2 * b), Nat.mul_assoc, Nat.mul_comm b a, ← Nat.mul_assoc]

/-- `R` 偶、`Q` 奇的一步：分数严格下降（Q > 0）。 -/
theorem stepRaw_fracLt_of_R_even_Q_odd {Q R : Nat} (hQ : 0 < Q) (hR0 : R % 2 = 0)
    (hQodd : ¬ Q % 2 = 0) : fracLt (stepRaw Q R).Q (stepRaw Q R).R Q R := by
  obtain ⟨m, rfl⟩ := even_has_double hR0
  have hQ1 : Q % 2 = 1 := by
    rcases Nat.mod_two_eq_zero_or_one Q with h | h
    · exact absurd h hQodd
    · exact h
  obtain ⟨t, ht⟩ : ∃ t, Q = 2 * t + 1 := ⟨Q / 2, by omega⟩
  subst ht
  unfold fracLt stepRaw
  rw [ite_eq_right (by omega : ¬ (2 * m) % 2 = 1)]
  rw [ite_eq_right hQodd]
  show (2 * t + 1 - 1) / 2 * (2 * m) < (2 * t + 1) * ((2 * m) / 2 + 1)
  have hL : (2 * t + 1 - 1) / 2 = t := by omega
  have hR : (2 * m) / 2 = m := Nat.mul_div_right m (by decide : 0 < 2)
  rw [hL, hR]
  have h1 : t * (2 * m) = 2 * t * m := by
    rw [Nat.mul_comm t (2 * m), Nat.mul_assoc, Nat.mul_comm m t, ← Nat.mul_assoc]
  have h2 : (2 * t + 1) * (m + 1) = 2 * t * m + 2 * t + m + 1 := by
    rw [Nat.add_mul, Nat.one_mul, Nat.mul_add, Nat.mul_one]
    omega
  rw [h1, h2]
  omega

/-- 单步不增（Q > 0）。 -/
theorem stepRaw_nonincreasing {Q R : Nat} (hQ : 0 < Q) :
    fracLt (stepRaw Q R).Q (stepRaw Q R).R Q R ∨
      fracEq (stepRaw Q R).Q (stepRaw Q R).R Q R := by
  by_cases hR1 : R % 2 = 1
  · exact Or.inl (stepRaw_fracLt_of_R_odd hQ hR1)
  · have hR0 : R % 2 = 0 := by
      rcases Nat.mod_two_eq_zero_or_one R with h | h
      · exact h
      · exact absurd h hR1
    by_cases hQ0 : Q % 2 = 0
    · exact Or.inr (stepRaw_fracEq_of_R_even_Q_even hR0 hQ0)
    · exact Or.inl (stepRaw_fracLt_of_R_even_Q_odd hQ hR0 hQ0)

/-- 分数不变时 Q 严格下降（Q > 0）。 -/
theorem stepRaw_Q_lt_of_fracEq {Q R : Nat} (hQ : 0 < Q)
    (heq : fracEq (stepRaw Q R).Q (stepRaw Q R).R Q R) : (stepRaw Q R).Q < Q := by
  by_cases hR1 : R % 2 = 1
  · exact absurd heq (fracLt_not_fracEq (stepRaw_fracLt_of_R_odd hQ hR1))
  · have hR0 : R % 2 = 0 := by
      rcases Nat.mod_two_eq_zero_or_one R with h | h
      · exact h
      · exact absurd h hR1
    by_cases hQ0 : Q % 2 = 0
    · unfold stepRaw
      rw [ite_eq_right hR1, ite_eq_left hQ0]
      show Q / 2 < Q
      omega
    · exact absurd heq (fracLt_not_fracEq (stepRaw_fracLt_of_R_even_Q_odd hQ hR0 hQ0))

/-! ## 序列层 -/

/-- 状态相等 ⇒ 分数相等。 -/
theorem stateEq_of_eq {s t : State} (h : s = t) : stateEq s t := by
  cases h
  exact fracEq_refl s.Q s.R

/-- 迭代对起点的分数不增。 -/
theorem iter_nonincreasing {s : State} (hR : 0 < s.R) (hQ : ∀ i, 0 < (iter s i).Q) :
    ∀ i, stateLt (iter s i) s ∨ stateEq (iter s i) s := by
  intro i
  induction i with
  | zero => exact Or.inr (fracEq_refl s.Q s.R)
  | succ i ih =>
    have hstep : stateLt (iter s (i + 1)) (iter s i) ∨ stateEq (iter s (i + 1)) (iter s i) :=
      stepRaw_nonincreasing (hQ i)
    have hR1 : 0 < (iter s (i + 1)).R := iter_valid s hR (i + 1)
    have hRi : 0 < (iter s i).R := iter_valid s hR i
    rcases hstep with hlt | heq
    · rcases ih with ihlt | iheq
      · exact Or.inl (fracLt_trans hR1 hR hlt ihlt)
      · exact Or.inl (fracLt_trans_eq hR hlt iheq)
    · rcases ih with ihlt | iheq
      · exact Or.inl (fracEq_trans_lt hR1 heq ihlt)
      · exact Or.inr (fracEq_trans hRi heq iheq)

/-- 一旦某步严格下降，之后所有状态都严格低于起点。 -/
theorem iter_fracLt_of_drop {s : State} (hR : 0 < s.R) (hQ : ∀ i, 0 < (iter s i).Q)
    {i : Nat} (hdrop : stateLt (iter s (i + 1)) (iter s i)) :
    ∀ m, i + 1 ≤ m → stateLt (iter s m) s := by
  intro m
  induction m with
  | zero => intro hle; omega
  | succ m ih =>
    intro hle
    by_cases hlt : i + 1 ≤ m
    · have hmlt : stateLt (iter s m) s := ih hlt
      have hstep : stateLt (iter s (m + 1)) (iter s m) ∨ stateEq (iter s (m + 1)) (iter s m) :=
        stepRaw_nonincreasing (hQ m)
      have hR1 : 0 < (iter s (m + 1)).R := iter_valid s hR (m + 1)
      rcases hstep with hd | he
      · exact fracLt_trans hR1 hR hd hmlt
      · exact fracEq_trans_lt hR1 he hmlt
    · have hm : m = i := by omega
      rw [hm]
      have hmono : stateLt (iter s i) s ∨ stateEq (iter s i) s := iter_nonincreasing hR hQ i
      have hR1 : 0 < (iter s (i + 1)).R := iter_valid s hR (i + 1)
      rcases hmono with hlt' | heq'
      · exact fracLt_trans hR1 hR hdrop hlt'
      · exact fracLt_trans_eq hR hdrop heq'

/-- 循环中每一步的分数都必须不变。 -/
theorem chain_all_eq {s : State} {k : Nat} (_hk : 0 < k) (hR : 0 < s.R)
    (hQ : ∀ i, 0 < (iter s i).Q) (hcycle : iter s k = s) :
    ∀ i, i < k → stateEq (iter s (i + 1)) (iter s i) := by
  intro i hi
  have hstep : stateLt (iter s (i + 1)) (iter s i) ∨ stateEq (iter s (i + 1)) (iter s i) :=
    stepRaw_nonincreasing (hQ i)
  rcases hstep with hlt | heq
  · exfalso
    have hltk : stateLt (iter s k) s := iter_fracLt_of_drop hR hQ hlt k (by omega)
    have heqk : stateEq (iter s k) s := stateEq_of_eq hcycle
    exact fracLt_not_fracEq hltk heqk
  · exact heq

/-- 全等链条下，Q 严格下降。 -/
theorem iter_Q_lt_of_chain {s : State} {k : Nat}
    (hQ : ∀ i, 0 < (iter s i).Q)
    (hchain : ∀ j, j < k → stateEq (iter s (j + 1)) (iter s j)) :
    ∀ i, 0 < i → i ≤ k → (iter s i).Q < s.Q := by
  intro i
  induction i with
  | zero => intro hi; omega
  | succ i ih =>
    intro hi hik
    by_cases hi0 : i = 0
    · subst hi0
      have heq : stateEq (iter s 1) (iter s 0) := hchain 0 (by omega)
      have hlt : (iter s 1).Q < s.Q := stepRaw_Q_lt_of_fracEq (hQ 0) heq
      simpa using hlt
    · have hipos : 0 < i := Nat.pos_of_ne_zero hi0
      have hltI : (iter s i).Q < s.Q := ih hipos (by omega)
      have heq : stateEq (iter s (i + 1)) (iter s i) := hchain i (by omega)
      have hltS : (iter s (i + 1)).Q < (iter s i).Q := stepRaw_Q_lt_of_fracEq (hQ i) heq
      exact Nat.lt_trans hltS hltI

/-- 论文主定理：循环中所有状态 `Q > 0` 时，非平凡循环不存在。 -/
theorem no_non_trivial_cycle (s : State) (hR : 0 < s.R) {k : Nat} (hk : 0 < k)
    (hQ : ∀ i, 0 < (iter s i).Q) (hcycle : iter s k = s) : False := by
  have hchain : ∀ j, j < k → stateEq (iter s (j + 1)) (iter s j) :=
    chain_all_eq hk hR hQ hcycle
  have hlt : (iter s k).Q < s.Q := iter_Q_lt_of_chain hQ hchain k hk (Nat.le_refl k)
  have hQeq : (iter s k).Q = s.Q := by rw [hcycle]
  omega

end FR
end Collatz
