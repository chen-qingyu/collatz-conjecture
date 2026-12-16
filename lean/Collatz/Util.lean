/-
  通用工具：带燃料的有界搜索「首次命中」。

  停时 / 2 进赋值都需要「最小的满足 p 的数」；这里用一个自带燃料的搜索结果，
  燃料由存在性证明中取出的见证给出。核心模块保持只依赖 Std。
-/
module

public import Std

@[expose] public section

namespace Collatz

/-- 从 `start` 出发、在 `fuel` 步内找第一个满足 `p` 的数；找不到时返回 `start + fuel`。 -/
def search (p : Nat → Prop) [DecidablePred p] : Nat → Nat → Nat
  | 0, start => start
  | fuel + 1, start => if p start then start else search p fuel (start + 1)

theorem search_zero (p : Nat → Prop) [DecidablePred p] (start : Nat) :
    search p 0 start = start := rfl

theorem search_succ (p : Nat → Prop) [DecidablePred p] (fuel start : Nat) :
    search p (fuel + 1) start = if p start then start else search p fuel (start + 1) :=
  rfl

/-- 只要 `[start, start + fuel)` 内存在命中，搜索结果就命中且不小于 `start`。 -/
theorem search_spec {p : Nat → Prop} [DecidablePred p] :
    ∀ fuel start, (∃ k, k < fuel ∧ p (start + k)) →
      p (search p fuel start) ∧ start ≤ search p fuel start := by
  intro fuel
  induction fuel with
  | zero =>
    intro start h
    rcases h with ⟨k, hk, _⟩
    omega
  | succ fuel ih =>
    intro start h
    rw [search_succ]
    by_cases hp : p start
    · rw [ite_eq_left hp]
      exact ⟨hp, Nat.le_refl start⟩
    · rw [ite_eq_right hp]
      have hw : ∃ k, k < fuel ∧ p (start + 1 + k) := by
        rcases h with ⟨k, hk, hpk⟩
        have hk1 : 1 ≤ k := by
          by_cases h0 : k = 0
          · subst h0
            exact absurd (by simpa using hpk) hp
          · omega
        refine ⟨k - 1, by omega, ?_⟩
        have he : start + 1 + (k - 1) = start + k := by omega
        rwa [he]
      obtain ⟨hps, hle⟩ := ih (start + 1) hw
      exact ⟨hps, by omega⟩

/-- 搜索结果之前的数都不满足 `p`。 -/
theorem search_min {p : Nat → Prop} [DecidablePred p] :
    ∀ fuel start, (∃ k, k < fuel ∧ p (start + k)) →
      ∀ j, start ≤ j → j < search p fuel start → ¬ p j := by
  intro fuel
  induction fuel with
  | zero =>
    intro start _ j _ hj
    rw [search_zero] at hj
    omega
  | succ fuel ih =>
    intro start h j hjstart hjlt
    rw [search_succ] at hjlt
    by_cases hp : p start
    · rw [ite_eq_left hp] at hjlt
      omega
    · rw [ite_eq_right hp] at hjlt
      have hw : ∃ k, k < fuel ∧ p (start + 1 + k) := by
        rcases h with ⟨k, hk, hpk⟩
        have hk1 : 1 ≤ k := by
          by_cases h0 : k = 0
          · subst h0
            exact absurd (by simpa using hpk) hp
          · omega
        refine ⟨k - 1, by omega, ?_⟩
        have he : start + 1 + (k - 1) = start + k := by omega
        rwa [he]
      by_cases hj0 : j = start
      · subst hj0
        exact hp
      · exact ih (start + 1) hw j (by omega) hjlt

/-- `search` 从 0 出发时的正确性。 -/
theorem search_spec_zero {p : Nat → Prop} [DecidablePred p] (fuel : Nat)
    (h : ∃ k, k < fuel ∧ p k) :
    p (search p fuel 0) ∧ 0 ≤ search p fuel 0 := by
  have h' : ∃ k, k < fuel ∧ p (0 + k) := by
    rcases h with ⟨k, hk, hpk⟩
    exact ⟨k, hk, by simpa using hpk⟩
  exact search_spec fuel 0 h'

/-- `search` 从 0 出发时的最小性。 -/
theorem search_min_zero {p : Nat → Prop} [DecidablePred p] (fuel : Nat)
    (h : ∃ k, k < fuel ∧ p k) {j : Nat} (hj : j < search p fuel 0) : ¬ p j := by
  have h' : ∃ k, k < fuel ∧ p (0 + k) := by
    rcases h with ⟨k, hk, hpk⟩
    exact ⟨k, hk, by simpa using hpk⟩
  exact search_min fuel 0 h' j (Nat.zero_le j) hj

end Collatz
