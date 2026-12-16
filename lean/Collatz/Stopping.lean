/-
  第一阶段：停时与总停时。

  首次命中直接用 Mathlib 的 `Nat.find`。
-/
module

public import Std
public import Mathlib.Data.Nat.Find
public import Collatz.Orbit

@[expose] public section

namespace Collatz

/-! ## 总停时 -/

/-- n 的总停时存在：轨道最终命中 1。 -/
def HasTotalStopping (n : Nat) : Prop := ∃ k : Nat, orbit n k = 1

/-- 总停时：首次命中 1 的步数。 -/
noncomputable def totalStopping (n : Nat) (h : HasTotalStopping n) : Nat :=
  Nat.find h

theorem totalStopping_spec {n : Nat} (h : HasTotalStopping n) :
    orbit n (totalStopping n h) = 1 :=
  Nat.find_spec h

/-- 总停时是最小性：任何命中 1 的步数都不比它小。 -/
theorem totalStopping_le {n : Nat} (h : HasTotalStopping n) {k : Nat}
    (hk : orbit n k = 1) : totalStopping n h ≤ k :=
  Nat.find_min' h hk

/-- 总停时为 0 当且仅当起点就是 1。 -/
theorem totalStopping_eq_zero_iff {n : Nat} (h : HasTotalStopping n) :
    totalStopping n h = 0 ↔ n = 1 := by
  constructor
  · intro h0
    have hs := totalStopping_spec h
    rw [h0, orbit_zero] at hs
    exact hs
  · intro hn
    have h' : orbit n 0 = 1 := by rw [orbit_zero, hn]
    have := totalStopping_le h h'
    omega

/-! ## 停时（首次降到 n 以下） -/

/-- n 的轨道至少有一次严格低于 n（n = 1 时不成立）。 -/
def Drops (n : Nat) : Prop := ∃ k : Nat, orbit n k < n

/-- 停时：首次严格低于 n 的步数。 -/
noncomputable def stoppingTime (n : Nat) (h : Drops n) : Nat :=
  Nat.find h

theorem stoppingTime_spec {n : Nat} (h : Drops n) :
    orbit n (stoppingTime n h) < n :=
  Nat.find_spec h

/-- 停时的最小性。 -/
theorem stoppingTime_le {n : Nat} (h : Drops n) {k : Nat} (hk : orbit n k < n) :
    stoppingTime n h ≤ k :=
  Nat.find_min' h hk

end Collatz
