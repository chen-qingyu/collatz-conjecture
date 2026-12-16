/-
  第一阶段（骨架）：循环的定义、平凡循环；
  非平凡循环的排除路线见第二阶段（对照 `papers/zenodo-25077247/FR_Collatz.lean`）。
-/
module

public import Std
public import Collatz.Basic
public import Collatz.Orbit

@[expose] public section

namespace Collatz

/-- n 的轨道经过 t > 0 步回到 n。 -/
def IsCycle (n t : Nat) : Prop := 0 < t ∧ orbit n t = n

/-- 存在非平凡循环：某个 n > 1 出发的轨道回到自身。 -/
def HasNontrivialCycle : Prop := ∃ n t, 1 < n ∧ IsCycle n t

/-- 循环轨道是周期序列：`a_{t+j} = a_j`。 -/
theorem orbit_add_of_cycle {n t : Nat} (h : IsCycle n t) (j : Nat) :
    orbit n (t + j) = orbit n j := by
  rw [orbit_add, h.2]

/-- 1 处于 3-循环 1 → 4 → 2 → 1；0 是不动点。 -/
theorem cycle_one : IsCycle 1 3 := ⟨by decide, T_three_step_one⟩

/-- 0 是退化的一步循环。 -/
theorem cycle_zero : IsCycle 0 1 := ⟨by decide, by decide⟩

/-- 一步的循环只可能是 0 这个退化点。 -/
theorem cycle_one_step {n : Nat} (h : IsCycle n 1) : n = 0 := by
  have h' := h.2
  rw [orbit_one] at h'
  exact (T_eq_self_iff n).1 h'

/-- `HasNontrivialCycle` 的展开形式。 -/
theorem nontrivial_cycle_iff :
    HasNontrivialCycle ↔ ∃ n t, 1 < n ∧ 0 < t ∧ orbit n t = n :=
  Iff.rfl

end Collatz
