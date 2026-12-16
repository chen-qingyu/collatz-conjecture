/-
  第一阶段（骨架）：发散与有界的定义，以及二者互补的基本关系。

  发散情形的势函数与极限论证属于长期方向，见 `lean/README.md`。
-/
module

public import Std
public import Collatz.Orbit

@[expose] public section

namespace Collatz

/-- 轨道发散：任意高度都会被超过。 -/
def Diverges (n : Nat) : Prop := ∀ B : Nat, ∃ k : Nat, B < orbit n k

/-- 轨道有界。 -/
def Bounded (n : Nat) : Prop := ∃ B : Nat, ∀ k : Nat, orbit n k ≤ B

/-- 轨道永不命中 1（猜想若失败，某个正整数的轨道必然如此）。 -/
def AvoidsOne (n : Nat) : Prop := ∀ k : Nat, orbit n k ≠ 1

/-- 发散与有界互斥。 -/
theorem not_bounded_of_diverges {n : Nat} (h : Diverges n) : ¬ Bounded n := by
  rintro ⟨B, hB⟩
  obtain ⟨k, hk⟩ := h B
  exact absurd (hB k) (by omega)

/-- 有界与发散互补（需要排中律）。 -/
theorem diverges_of_not_bounded {n : Nat} (h : ¬ Bounded n) : Diverges n := by
  intro B
  by_cases hex : ∃ k, B < orbit n k
  · exact hex
  · exfalso
    apply h
    refine ⟨B, fun k => ?_⟩
    by_cases hk : B < orbit n k
    · exact absurd ⟨k, hk⟩ hex
    · omega

/-- 发散等价于无界。 -/
theorem diverges_iff_not_bounded (n : Nat) : Diverges n ↔ ¬ Bounded n :=
  ⟨not_bounded_of_diverges, diverges_of_not_bounded⟩

end Collatz
