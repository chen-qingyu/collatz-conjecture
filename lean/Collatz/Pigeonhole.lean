/-
  有限鸽笼，以及论文 `FR_Collatz.lean` 里 `pigeonhole` axiom 的证明。

  核心模块只依赖 Std，所以用 `List.Nodup` 自己证计数形式：
  取值都小于 n 的无重复列表长度不超过 n。由此得到：
  * 有界序列必有重复（`exists_repeat_of_bounded`）；
  * 有界轨道必进入正长度循环（`bounded_imp_cycle`）；
  * 论文的 `pigeonhole`：同一 `decomp` 下的状态序列必重复
    （`state_pigeonhole`）——因为 `decomp` 已给出 Q、R ≤ n，状态落在有限集里。

  于是论文 8 条 axiom 全部成为定理，见 `lean/README.md` 的甄别表。
-/
module

public import Std
public import Collatz.Orbit
public import Collatz.Divergence
public import Collatz.FR

@[expose] public section

namespace Collatz

/-! ## 列表版的有限鸽笼 -/

/-- 无重复列表里不会出现自身元素被 `erase` 之后还残留的情况。 -/
theorem not_mem_erase_self_of_nodup (l : List Nat) (n : Nat) (h : l.Nodup) :
    n ∉ l.erase n := by
  induction l with
  | nil => simp
  | cons a t ih =>
    have h' := List.nodup_cons.mp h
    rw [List.erase_cons]
    by_cases hb : (a == n) = true
    · rw [ite_eq_left hb]
      have han : a = n := beq_iff_eq.mp hb
      have h1 : a ∉ t := h'.1
      rw [han] at h1
      exact h1
    · rw [ite_eq_right hb]
      intro hmem
      rw [List.mem_cons] at hmem
      rcases hmem with hna | hmn
      · have han : a = n := hna.symm
        rw [han] at hb
        exact hb (beq_self_eq_true n)
      · exact ih h'.2 hmn

/-- 有限鸽笼的计数形式：`n` 个以下取值、无重复的列表长度不超过 `n`。 -/
theorem nodup_length_le (l : List Nat) (n : Nat) (h : l.Nodup)
    (hb : ∀ x, x ∈ l → x < n) : l.length ≤ n := by
  induction n generalizing l with
  | zero =>
    cases l with
    | nil => simp
    | cons a t =>
      have ha := hb a (by simp)
      omega
  | succ n ih =>
    by_cases hmem : n ∈ l
    · have hlen := List.length_erase_of_mem hmem
      have hnd : (l.erase n).Nodup := List.Nodup.erase n h
      have hb' : ∀ x, x ∈ l.erase n → x < n := by
        intro x hx
        have hxl : x ∈ l := List.mem_of_mem_erase hx
        have hxlt : x < n + 1 := hb x hxl
        have hxne : x ≠ n := by
          intro hxn
          rw [hxn] at hx
          exact not_mem_erase_self_of_nodup l n h hx
        omega
      have := ih (l.erase n) hnd hb'
      omega
    · have hb' : ∀ x, x ∈ l → x < n := by
        intro x hx
        have hxlt : x < n + 1 := hb x hx
        have hxne : x ≠ n := fun hxn => hmem (hxn ▸ hx)
        omega
      have := ih l h hb'
      omega

/-- 有界序列必有重复：取值都在 `[0, B]` 内，则前 `B + 2` 项里有两项相同。 -/
theorem exists_repeat_of_bounded (f : Nat → Nat) (B : Nat) (h : ∀ k, f k ≤ B) :
    ∃ i j, i < j ∧ f i = f j := by
  by_cases hrep : ∃ i j, i < j ∧ f i = f j
  · exact hrep
  · exfalso
    have hne : ∀ a b, a ≠ b → f a ≠ f b := by
      intro a b hab heq
      rcases Nat.lt_or_gt_of_ne hab with hlt | hlt
      · exact hrep ⟨a, b, hlt, heq⟩
      · exact hrep ⟨b, a, hlt, heq.symm⟩
    have hnd : (List.map f (List.range (B + 2))).Nodup :=
      List.Pairwise.map f hne List.nodup_range
    have hlen : (List.map f (List.range (B + 2))).length = B + 2 := by
      rw [List.length_map, List.length_range]
    have hbnd : ∀ x, x ∈ List.map f (List.range (B + 2)) → x < B + 1 := by
      intro x hx
      rw [List.mem_map] at hx
      obtain ⟨k, _, rfl⟩ := hx
      have hk := h k
      omega
    have hle := nodup_length_le (List.map f (List.range (B + 2))) (B + 1) hnd hbnd
    omega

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

/-- 把不超过 `B` 的状态编码成一个自然数（混合进制）。 -/
def encodeState (B : Nat) (s : FR.State) : Nat := s.Q * (B + 1) + s.R

/-- 上界以内该编码是单射。 -/
theorem encodeState_inj {B : Nat} {s t : FR.State} (hQ : s.Q ≤ B) (hR : s.R ≤ B)
    (hQ' : t.Q ≤ B) (hR' : t.R ≤ B) (h : encodeState B s = encodeState B t) : s = t := by
  unfold encodeState at h
  have hRlt : s.R < B + 1 := by omega
  have hRlt' : t.R < B + 1 := by omega
  have hRmod : s.R = t.R := by
    have h1 : (s.Q * (B + 1) + s.R) % (B + 1) = s.R := by
      rw [Nat.mul_comm s.Q (B + 1), Nat.mul_add_mod, Nat.mod_eq_of_lt hRlt]
    have h2 : (t.Q * (B + 1) + t.R) % (B + 1) = t.R := by
      rw [Nat.mul_comm t.Q (B + 1), Nat.mul_add_mod, Nat.mod_eq_of_lt hRlt']
    rw [← h1, ← h2, h]
  have hQeq : s.Q = t.Q := by
    have hq : s.Q * (B + 1) = t.Q * (B + 1) := by
      rw [hRmod] at h
      omega
    exact Nat.mul_right_cancel (by omega : 0 < B + 1) hq
  obtain ⟨q, r⟩ := s
  obtain ⟨q', r'⟩ := t
  simp_all

/-- 论文的 `pigeonhole` axiom：同一分解下的状态序列必出现重复。
（`decomp` 已经给出 Q、R ≤ n，所以状态只落在有限集里，鸽笼即可。） -/
theorem state_pigeonhole (n : Nat) (f : Nat → FR.State)
    (h : ∀ k, FR.decomp n (f k)) : ∃ k m, k < m ∧ f k = f m := by
  have hbound : ∀ k, encodeState n (f k) ≤ n * (n + 1) + n := by
    intro k
    have h1 : (f k).Q ≤ n := (decomp_bounds (h k)).1
    have h2 : (f k).R ≤ n := (decomp_bounds (h k)).2
    have h3 : (f k).Q * (n + 1) ≤ n * (n + 1) := Nat.mul_le_mul_right (n + 1) h1
    show (f k).Q * (n + 1) + (f k).R ≤ n * (n + 1) + n
    omega
  obtain ⟨k, m, hkm, heq⟩ :=
    exists_repeat_of_bounded (fun k => encodeState n (f k)) (n * (n + 1) + n) hbound
  exact ⟨k, m, hkm,
    encodeState_inj (decomp_bounds (h k)).1 (decomp_bounds (h k)).2
      (decomp_bounds (h m)).1 (decomp_bounds (h m)).2 heq⟩

end Collatz
