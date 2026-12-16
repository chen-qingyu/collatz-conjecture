/-
  有限鸽笼，以及论文 `FR_Collatz.lean` 里 `pigeonhole` axiom 的证明。

  使用 Mathlib 的 `Finite.exists_ne_map_eq_of_infinite`：
  * 有界序列必有重复（`exists_repeat_of_bounded`）；
  * 有界轨道必进入正长度循环（`bounded_imp_cycle`）；
  * 论文的 `pigeonhole`：同一 `decomp` 下的状态序列必重复
    （`state_pigeonhole`）——`decomp` 给出 Q、R ≤ n，状态落在有限集里。

  于是论文 8 条 axiom 全部成为定理，见 `lean/README.md` 的甄别表。
-/
module

public import Std
public import Mathlib.Data.Fintype.Pigeonhole
public import Mathlib.Data.Fintype.Prod
public import Collatz.Orbit
public import Collatz.Divergence
public import Collatz.FR

@[expose] public section

namespace Collatz

/-! ## 有限鸽笼 -/

/-- 有界序列必有重复：取值都在 `[0, B]` 内。 -/
theorem exists_repeat_of_bounded (f : Nat → Nat) (B : Nat) (h : ∀ k, f k ≤ B) :
    ∃ i j, i < j ∧ f i = f j := by
  let g : Nat → Fin (B + 1) := fun k => ⟨f k, by have := h k; omega⟩
  obtain ⟨x, y, hxy, hfg⟩ := Finite.exists_ne_map_eq_of_infinite g
  have hval : f x = f y := by
    simpa [g] using congrArg Fin.val hfg
  rcases Nat.lt_or_gt_of_ne hxy with hlt | hgt
  · exact ⟨x, y, hlt, hval⟩
  · exact ⟨y, x, hgt, hval.symm⟩

/-- 有界轨道必出现重复。 -/
theorem bounded_imp_repeat {n : Nat} (hb : Bounded n) :
    ∃ i j, i < j ∧ orbit n i = orbit n j := by
  obtain ⟨B, hB⟩ := hb
  exact exists_repeat_of_bounded (orbit n) B hB

/-- 轨道重复 ⇒ 轨道进入一个正长度循环。 -/
theorem cycle_of_repeat {n i j : Nat} (hij : i < j) (heq : orbit n i = orbit n j) :
    ∃ t, 0 < t ∧ orbit (orbit n i) t = orbit n i := by
  refine ⟨j - i, by omega, ?_⟩
  have hsum : i + (j - i) = j := by omega
  have hadd : orbit n (i + (j - i)) = orbit (orbit n i) (j - i) := orbit_add n i (j - i)
  rw [hsum, ← heq] at hadd
  exact hadd.symm

/-- **有界轨道最终周期**：有界轨道必含一个正长度循环。 -/
theorem bounded_imp_cycle {n : Nat} (hb : Bounded n) :
    ∃ x t, 0 < t ∧ orbit x t = x := by
  obtain ⟨i, j, hij, heq⟩ := bounded_imp_repeat hb
  obtain ⟨t, ht, hcyc⟩ := cycle_of_repeat hij heq
  exact ⟨orbit n i, t, ht, hcyc⟩

/-! ## FR 论文的 `pigeonhole` 作为定理 -/

/-- 分解自动给出 Q、R 的上界。 -/
theorem decomp_bounds {n : Nat} {s : FR.State} (h : FR.decomp n s) :
    s.Q ≤ n ∧ s.R ≤ n := by
  rcases h with ⟨h_eq, h_valid⟩
  constructor <;> omega

/-- 论文的 `pigeonhole` axiom：同一分解下的状态序列必出现重复。
（`decomp` 已经给出 Q、R ≤ n，所以状态只落在有限集里，鸽笼即可。） -/
theorem state_pigeonhole (n : Nat) (f : Nat → FR.State)
    (h : ∀ k, FR.decomp n (f k)) : ∃ k m, k < m ∧ f k = f m := by
  let g : Nat → Fin (n + 1) × Fin (n + 1) := fun k =>
    (⟨(f k).Q, by have hb := decomp_bounds (h k); omega⟩,
     ⟨(f k).R, by have hb := decomp_bounds (h k); omega⟩)
  obtain ⟨x, y, hxy, hfg⟩ := Finite.exists_ne_map_eq_of_infinite g
  have hQ : (f x).Q = (f y).Q := by
    simpa [g] using congrArg (Fin.val ∘ Prod.fst) hfg
  have hR : (f x).R = (f y).R := by
    simpa [g] using congrArg (Fin.val ∘ Prod.snd) hfg
  have hfy : f x = f y := by
    cases hx : f x
    cases hy : f y
    simp_all
  rcases Nat.lt_or_gt_of_ne hxy with hlt | hgt
  · exact ⟨x, y, hlt, hfy⟩
  · exact ⟨y, x, hgt, hfy.symm⟩

end Collatz
