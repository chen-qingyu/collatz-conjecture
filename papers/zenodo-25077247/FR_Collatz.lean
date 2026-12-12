-- [EN] Summary: This formalization studies the non-trivial cycle problem of Collatz orbits using the FR-state framework.
-- All reasoning assumes that the orbit does not diverge to infinity.
-- Under the listed axioms, the proof shows that no non-trivial cycle exists when every state along the orbit satisfies Q > 0 and R > 0.
-- This is not a complete proof of the Collatz conjecture, for the following reasons:
-- 1. The result does not cover the boundary case Q = 0; the Q = 0 case is handled by the concavity conjecture for the FR Phase‑Transition Function in the original paper.
-- 2. The pigeonhole axiom encodes the bounded-orbit premise, under the assumption that the orbit does not diverge.
-- 3. Order properties for fraction comparison are stated as placeholder axioms for now; they are expected to be provable from the definitions.
-- 4. This argument does not rule out orbits escaping to infinity. Divergent orbits are addressed by Conjecture on Limit Truncation of FR Potential Function $x=Q/R$ in the original paper.
-- Corresponding author of the paper: Fei Ren, Bureau of Culture, Tourism of Yuecheng District,Shaoxing city,China, hust_renfei@alumni.hust.edu.cn.
-- Originator of the FR Decoupling‑by‑Bisection idea and author of the Lean formalization: Fuwen Ren, Shaoxing Yangming High School,China, 1725806682@qq.com

import Std



-- [EN] Section 0: Base Collatz definition

def collatz (n : Nat) : Nat :=
  if n % 2 = 0 then n / 2 else 3 * n + 1



-- [EN] Section 1: FRState structure, validity, decomposition

structure FRState where
  Q : Nat
  R : Nat
deriving BEq, Repr

def fr_valid (s : FRState) : Prop := 0 < s.R
def fr_decomp (n : Nat) (s : FRState) : Prop :=
  n = 2 * s.Q + s.R ∧ fr_valid s

def fr_init (n : Nat) (_h_n_odd : n % 2 = 1) : FRState :=
  { Q := (n - 1) / 2, R := 1 }

theorem fr_init_correct (n : Nat) (h_n_odd : n % 2 = 1) :
  fr_decomp n (fr_init n h_n_odd) := by
  constructor
  · simp [fr_init] <;> omega
  · exact Nat.zero_lt_one



-- [EN] Section 2: FR step definition, validity preservation, equivalence to Collatz

def fr_step_raw (Q R : Nat) : FRState :=
  if R % 2 = 1 then
    { Q := 3 * Q, R := 3 * R + 1 }
  else if Q % 2 = 0 then
    { Q := Q / 2, R := R / 2 }
  else
    { Q := (Q - 1) / 2, R := R / 2 + 1 }

def fr_step (s : FRState) : FRState := fr_step_raw s.Q s.R

theorem fr_step_valid (s : FRState) (h : fr_valid s) : fr_valid (fr_step s) := by
  have hR : 0 < s.R := h
  by_cases hRodd : s.R % 2 = 1
  · rw [fr_step, fr_step_raw, ite_eq_left hRodd]
    simp [fr_valid] <;> omega
  · by_cases hQeven : s.Q % 2 = 0
    · rw [fr_step, fr_step_raw, ite_eq_right hRodd, ite_eq_left hQeven]
      simp [fr_valid] <;> omega
    · rw [fr_step, fr_step_raw, ite_eq_right hRodd, ite_eq_right hQeven]
      simp [fr_valid] <;> omega

theorem fr_equivalence (n : Nat) (s : FRState) (h_decomp : fr_decomp n s) :
  fr_decomp (collatz n) (fr_step s) := by
  rcases h_decomp with ⟨h_eq, h_valid⟩
  have hR : 0 < s.R := h_valid
  by_cases hRodd : s.R % 2 = 1
  · rw [fr_step, fr_step_raw, ite_eq_left hRodd]
    have h_n_odd : n % 2 = 1 := by rw [h_eq] <;> omega
    have h_collatz : collatz n = 3 * n + 1 := by
      rw [collatz]
      apply ite_eq_right <;> omega
    rw [h_collatz]
    dsimp only [fr_decomp, fr_valid]
    constructor
    · have h_arith : 3 * n + 1 = 2 * (3 * s.Q) + (3 * s.R + 1) := by rw [h_eq] <;> omega
      exact h_arith
    · omega
  · have hReven : s.R % 2 = 0 := by omega
    by_cases hQeven : s.Q % 2 = 0
    · rw [fr_step, fr_step_raw, ite_eq_right hRodd, ite_eq_left hQeven]
      have h_n_even : n % 2 = 0 := by rw [h_eq] <;> omega
      have h_collatz : collatz n = n / 2 := by
        rw [collatz]
        apply ite_eq_left <;> omega
      rw [h_collatz]
      dsimp only [fr_decomp, fr_valid]
      constructor
      · have h_arith : n / 2 = 2 * (s.Q / 2) + (s.R / 2) := by rw [h_eq] <;> omega
        exact h_arith
      · omega
    · rw [fr_step, fr_step_raw, ite_eq_right hRodd, ite_eq_right hQeven]
      have h_n_even : n % 2 = 0 := by rw [h_eq] <;> omega
      have h_collatz : collatz n = n / 2 := by
        rw [collatz]
        apply ite_eq_left <;> omega
      rw [h_collatz]
      dsimp only [fr_decomp, fr_valid]
      constructor
      · have h_arith : n / 2 = 2 * ((s.Q - 1) / 2) + ((s.R / 2) + 1) := by rw [h_eq] <;> omega
        exact h_arith
      · omega



-- [EN] Section 3: Iterated versions of FR and Collatz maps

def fr_iter (s : FRState) (k : Nat) : FRState :=
  match k with
  | 0 => s
  | k + 1 => fr_step (fr_iter s k)

def collatz_iter (n : Nat) (k : Nat) : Nat :=
  match k with
  | 0 => n
  | k + 1 => collatz (collatz_iter n k)

theorem fr_iter_equiv (n : Nat) (s : FRState) (h_decomp : fr_decomp n s) (k : Nat) :
  fr_decomp (collatz_iter n k) (fr_iter s k) := by
  induction k with
  | zero =>
    simp [fr_iter, collatz_iter]
    exact h_decomp
  | succ k ih =>
    simp [fr_iter, collatz_iter]
    exact fr_equivalence (collatz_iter n k) (fr_iter s k) ih



-- [EN] Section 4: n_of, Q=0 invariant, bounds

def n_of (s : FRState) : Nat := 2 * s.Q + s.R

theorem fr_Q_zero_invariant (s : FRState) (h : s.Q = 0) : (fr_step s).Q = 0 := by
  let Q := s.Q
  let R := s.R
  have hQ : Q = 0 := h
  have h_step_def : fr_step s = fr_step_raw Q R := by rfl
  rw [h_step_def, hQ]
  by_cases hRodd : R % 2 = 1
  · rw [fr_step_raw, ite_eq_left hRodd] <;> simp
  · have hRnotodd : ¬ (R % 2 = 1) := hRodd
    rw [fr_step_raw, ite_eq_right hRnotodd]
    have h0mod2 : (0 % 2 = 0) := by simp
    rw [ite_eq_left h0mod2] <;> simp

theorem fr_Q_zero_iter_invariant (s : FRState) (k : Nat) (h : (fr_iter s k).Q = 0) :
  ∀ m : Nat, (fr_iter s (k + m)).Q = 0 := by
  intro m
  induction m with
  | zero => simpa using h
  | succ m ih =>
    have h_add : k + (m + 1) = (k + m) + 1 := by omega
    have h1 : fr_iter s ((k + m) + 1) = fr_step (fr_iter s (k + m)) := by simp [fr_iter]
    have goal : (fr_iter s (k + (m + 1))).Q = 0 := by
      rw [h_add, h1]
      exact fr_Q_zero_invariant (fr_iter s (k + m)) ih
    exact goal

theorem fr_decomp_bounds (n : Nat) (s : FRState) (h : fr_decomp n s) :
  s.Q ≤ n ∧ s.R ≤ n := by
  rcases h with ⟨h_eq, _⟩
  have h1 : n = 2 * s.Q + s.R := h_eq
  have hq : s.Q ≤ n := by omega
  have hr : s.R ≤ n := by omega
  exact ⟨hq, hr⟩



-- [EN] Section 5: Pigeonhole axiom, repeated state, cycle extraction

/--
Axiom: pigeonhole principle under the bounded-orbit assumption.
We assume that the FR orbit stays within a finite set of states,
so the infinite sequence `f` must repeat some state.
This axiom corresponds to the hypothesis that the orbit does not diverge to infinity.
-/
axiom pigeonhole (n : Nat) (f : Nat → FRState)
  (h : ∀ k : Nat, fr_decomp n (f k)) :
  ∃ k m : Nat, k < m ∧ f k = f m



theorem fr_iter_valid (s : FRState) (h : fr_valid s) :
  ∀ k : Nat, fr_valid (fr_iter s k) := by
  intro k
  induction k with
  | zero => simpa [fr_iter] using h
  | succ k ih =>
    simp [fr_iter]
    exact fr_step_valid (fr_iter s k) ih

theorem pigeonhole_has_repeat (s : FRState) (h_valid : fr_valid s)
  (h_n_const : ∀ k : Nat, n_of (fr_iter s k) = n_of s) :
  ∃ k m : Nat, k < m ∧ fr_iter s k = fr_iter s m := by
  let n := n_of s
  let f : Nat → FRState := fr_iter s
  have h1 : ∀ k : Nat, fr_decomp n (f k) := by
    intro k
    have h_eq : n_of (f k) = n := h_n_const k
    have h_valid_k : fr_valid (f k) := fr_iter_valid s h_valid k
    have h_eq' : n = 2 * (f k).Q + (f k).R := by
      dsimp [n_of] at h_eq
      exact Eq.symm h_eq
    exact ⟨h_eq', h_valid_k⟩
  exact pigeonhole n f h1

theorem fr_iter_add (s : FRState) (a b : Nat) :
  fr_iter s (a + b) = fr_iter (fr_iter s a) b := by
  induction b with
  | zero =>
    simp [fr_iter]
  | succ b ih =>
    simp [fr_iter, ih]
    <;> rfl

theorem repeat_implies_cycle (s : FRState) (k m : Nat)
  (hkm : k < m) (heq : fr_iter s k = fr_iter s m) :
  ∃ t : Nat, t > 0 ∧ fr_iter (fr_iter s k) t = fr_iter s k := by
  let t := m - k
  have ht_pos : t > 0 := by omega
  have h_sum : k + t = m := by omega
  have h_add : fr_iter s (k + t) = fr_iter (fr_iter s k) t := fr_iter_add s k t
  have h2 : fr_iter s m = fr_iter (fr_iter s k) t := by
    rw [h_sum] at h_add
    exact h_add
  have h_goal : fr_iter (fr_iter s k) t = fr_iter s k := by
    rw [← h2, heq]
  exact ⟨t, ht_pos, h_goal⟩



-- [EN] Section 6: Lift FR cycle back to Collatz cycle
theorem n_of_fr_step (s : FRState) (n : Nat) (h : fr_decomp n s) :
  n_of (fr_step s) = collatz n := by
  have h' := fr_equivalence n s h
  rcases h' with ⟨h_eq, _⟩
  have h_def : n_of (fr_step s) = 2 * (fr_step s).Q + (fr_step s).R := by
    dsimp [n_of]
  rw [h_def]
  exact Eq.symm h_eq

theorem n_of_fr_iter (s : FRState) (n : Nat) (h : fr_decomp n s) (k : Nat) :
  n_of (fr_iter s k) = collatz_iter n k := by
  induction k with
  | zero =>
    simp [fr_iter, collatz_iter]
    rcases h with ⟨h_eq, _⟩
    have h_def : n_of s = 2 * s.Q + s.R := by rfl
    have h_link : 2 * s.Q + s.R = n := Eq.symm h_eq
    calc
      n_of s = 2 * s.Q + s.R := h_def
      _ = n := h_link
  | succ k ih =>
    have h_step_eq : fr_iter s (k + 1) = fr_step (fr_iter s k) := by
      simp [fr_iter]
    have h_decomp_k : fr_decomp (collatz_iter n k) (fr_iter s k) :=
      fr_iter_equiv n s h k
    have h2 : n_of (fr_step (fr_iter s k)) = collatz (collatz_iter n k) :=
      n_of_fr_step (fr_iter s k) (collatz_iter n k) h_decomp_k
    have h_goal : n_of (fr_iter s (k + 1)) = collatz (collatz_iter n k) := by
      rw [h_step_eq]
      exact h2
    simpa [collatz_iter] using h_goal

theorem fr_cycle_implies_collatz_cycle (s : FRState) (n : Nat) (h : fr_decomp n s)
  (t : Nat) (_ht_pos : t > 0) (h_cycle : fr_iter s t = s) :
  collatz_iter n t = n := by
  have h_main : n_of (fr_iter s t) = collatz_iter n t := n_of_fr_iter s n h t
  rw [h_cycle] at h_main
  have h_s : n_of s = n := by
    rcases h with ⟨h_eq, _⟩
    have h_def : n_of s = 2 * s.Q + s.R := by rfl
    have h_link : 2 * s.Q + s.R = n := Eq.symm h_eq
    calc
      n_of s = 2 * s.Q + s.R := h_def
      _ = n := h_link
  rw [h_s] at h_main
  exact Eq.symm h_main

theorem collatz_iter_add (n : Nat) (a b : Nat) :
  collatz_iter n (a + b) = collatz_iter (collatz_iter n a) b := by
  induction b with
  | zero =>
    simp [collatz_iter]
  | succ b ih =>
    simp [collatz_iter, ih]
    <;> rfl

theorem repeat_state_gives_collatz_cycle (s : FRState) (n : Nat) (_h_valid : fr_valid s)
  (h : fr_decomp n s) :
  (∃ k m : Nat, k < m ∧ fr_iter s k = fr_iter s m) →
  (∃ x t : Nat, t > 0 ∧ collatz_iter x t = x) := by
  intro h_repeat
  rcases h_repeat with ⟨k, m, hkm, heq⟩
  have h_cycle : ∃ t' : Nat, t' > 0 ∧ fr_iter (fr_iter s k) t' = fr_iter s k :=
    repeat_implies_cycle s k m hkm heq
  rcases h_cycle with ⟨t', ht'_pos, h_t_cycle⟩
  let s0 := fr_iter s k
  let x := collatz_iter n k
  have h_decomp_s0 : fr_decomp x s0 := fr_iter_equiv n s h k
  have h_coll_cycle : collatz_iter x t' = x :=
    fr_cycle_implies_collatz_cycle s0 x h_decomp_s0 t' ht'_pos h_t_cycle
  exact ⟨x, t', ht'_pos, h_coll_cycle⟩



-- [EN] Section 7: Fraction comparison Q/R, cross multiplication style

def frac_lt (Q₁ R₁ Q₂ R₂ : Nat) (_hR₁ : 0 < R₁) (_hR₂ : 0 < R₂) : Prop :=
  Q₁ * R₂ < Q₂ * R₁

def frac_eq (Q₁ R₁ Q₂ R₂ : Nat) (_hR₁ : 0 < R₁) (_hR₂ : 0 < R₂) : Prop :=
  Q₁ * R₂ = Q₂ * R₁

theorem fr_step_raw_Q0 (R : Nat) : (fr_step_raw 0 R).Q = 0 := by
  by_cases hRodd : R % 2 = 1
  · rw [fr_step_raw, ite_eq_left hRodd] <;> rfl
  · rw [fr_step_raw, ite_eq_right hRodd] <;> rfl

theorem even_has_double (n : Nat) : n % 2 = 0 → ∃ k : Nat, n = 2 * k := by
  intro h
  refine ⟨n / 2, ?_⟩
  omega


theorem case_tree (Q R : Nat) (hR : 0 < R) :
  (Q = 0 → frac_eq (fr_step_raw Q R).Q (fr_step_raw Q R).R Q R
    (fr_step_valid ⟨Q, R⟩ hR) hR) ∧
  (0 < Q →
    ( (R % 2 = 1 → frac_lt (fr_step_raw Q R).Q (fr_step_raw Q R).R Q R
        (fr_step_valid ⟨Q, R⟩ hR) hR)
    ∧ (R % 2 = 0 →
        ( (Q % 2 = 0 → frac_eq (fr_step_raw Q R).Q (fr_step_raw Q R).R Q R
            (fr_step_valid ⟨Q, R⟩ hR) hR)
        ∧ (¬ (Q % 2 = 0) → frac_lt (fr_step_raw Q R).Q (fr_step_raw Q R).R Q R
            (fr_step_valid ⟨Q, R⟩ hR) hR) )
      )
    )
  ) := by
  constructor

  -- first1：Q = 0
  · intro hQ0
    have h1 : (fr_step_raw Q R).Q = 0 := by
      rw [hQ0]
      exact fr_step_raw_Q0 R

    dsimp [frac_eq]
    rw [h1, hQ0]

    have hA : 0 * R = 0 := Nat.zero_mul R
    have hB : 0 * (fr_step_raw 0 R).R = 0 := Nat.zero_mul ((fr_step_raw 0 R).R)
    rw [hA, hB]


  -- second2：Q > 0
  · intro hQpos
    constructor

    -- branch 2.1：R % 2 = 1  （R odd）
    · intro hRodd
      have hS : (fr_step_raw Q R).Q = 3 * Q := by
        rw [fr_step_raw, ite_eq_left hRodd] <;> rfl
      have hT : (fr_step_raw Q R).R = 3 * R + 1 := by
        rw [fr_step_raw, ite_eq_left hRodd] <;> rfl

      dsimp [frac_lt]
      rw [hS, hT]

      have h_eqA : (3 * Q) * R = 3 * (Q * R) := Nat.mul_assoc 3 Q R
      have h_eqB : Q * (3 * R) = (Q * 3) * R := Eq.symm (Nat.mul_assoc Q 3 R)
      have h_eqB2 : Q * 3 = 3 * Q := Nat.mul_comm Q 3
      have h_eqB3 : (Q * 3) * R = (3 * Q) * R := by rw [h_eqB2]
      have h_eqB4 : Q * (3 * R) = 3 * (Q * R) := by
        rw [h_eqB, h_eqB3, h_eqA]

      have h_eqC : Q * (3 * R + 1) = Q * (3 * R) + Q * 1 := Nat.mul_add Q (3 * R) 1
      have h_eqD : Q * 1 = Q := by simp
      have h_final : Q * (3 * R + 1) = 3 * (Q * R) + Q := by
        rw [h_eqC, h_eqD, h_eqB4]

      rw [h_eqA, h_final]
      apply Nat.lt_add_of_pos_right
      exact hQpos


    -- branch 2.2：R % 2 = 0  （R even）
    · intro hReven
      have hNotRodd : ¬ (R % 2 = 1) := by
        intro h
        rw [hReven] at h
        <;> omega

      constructor

      -- subbranch2.2.1：Q % 2 = 0 （Q even，R even）
      · intro hQeven
        have hS : (fr_step_raw Q R).Q = Q / 2 := by
          rw [fr_step_raw, ite_eq_right hNotRodd, ite_eq_left hQeven] <;> rfl
        have hT : (fr_step_raw Q R).R = R / 2 := by
          rw [fr_step_raw, ite_eq_right hNotRodd, ite_eq_left hQeven] <;> rfl

        dsimp [frac_eq]
        rw [hS, hT]

        have hQdouble : ∃ k, Q = 2 * k := even_has_double Q hQeven
        have hRdouble : ∃ m, R = 2 * m := even_has_double R hReven
        rcases hQdouble with ⟨k, hk⟩
        rcases hRdouble with ⟨m, hm⟩

        rw [hk, hm]
        <;> simp [Nat.mul_comm, Nat.mul_left_comm]


      -- subbranch2.2.2：Q % 2 = 0 （Q odd，R even）
      · intro hNotQeven
        have hS : (fr_step_raw Q R).Q = (Q - 1) / 2 := by
          rw [fr_step_raw, ite_eq_right hNotRodd, ite_eq_right hNotQeven] <;> rfl
        have hT : (fr_step_raw Q R).R = R / 2 + 1 := by
          rw [fr_step_raw, ite_eq_right hNotRodd, ite_eq_right hNotQeven] <;> rfl

        dsimp [frac_lt]
        rw [hS, hT]

        have hRdouble : ∃ m, R = 2 * m := even_has_double R hReven
        rcases hRdouble with ⟨m, hm⟩
        have hm_pos : 0 < m := by
          have hRpos : 0 < R := hR
          rw [hm] at hRpos
          <;> omega

        have hQodd : Q % 2 = 1 := by omega
        have hq : ∃ t, Q = 2 * t + 1 := by
          refine ⟨Q / 2, ?_⟩
          omega
        rcases hq with ⟨t, ht⟩

        have hL : ((2 * t + 1 - 1) / 2) = t := by omega
        have hRdiv : (2 * m) / 2 = m := by omega

        have h_eq1 : (2 * t + 1) * (m + 1) = 2 * t * (m + 1) + 1 * (m + 1) := by
          simp [Nat.add_mul]
        have h_eq2 : 2 * t * (m + 1) + 1 * (m + 1) = 2 * t * m + 2 * t + (m + 1) := by
          simp [Nat.mul_add, Nat.add_assoc]
        have h_eq3 : 2 * t * m + 2 * t + (m + 1) = 2 * t * m + 2 * t + m + 1 := by
          simp [Nat.add_assoc]
        have h_eq4 : 2 * t * m + (2 * t + m + 1) = 2 * t * m + 2 * t + m + 1 := by
          simp [Nat.add_assoc]

        have h_main : 2 * t * m < (2 * t + 1) * (m + 1) := by
          calc
            2 * t * m
              < 2 * t * m + (2 * t + m + 1) := by omega
            _ = 2 * t * m + 2 * t + m + 1 := h_eq4
            _ = (2 * t + 1) * (m + 1) := by
              rw [←h_eq3, ←h_eq2, ←h_eq1]

        have h_comm : t * (2 * m) = 2 * t * m := by
          calc
            t * (2 * m)
              = t * 2 * m := by simp [Nat.mul_assoc]
            _ = 2 * t * m := by simp [Nat.mul_comm t 2]

        rw [ht, hm, hL, hRdiv, h_comm]
        exact h_main



-- [EN] Section 8: Axioms for fraction ordering

-- These axioms state standard properties of the fractional comparison
-- `frac_eq` and `frac_lt`. They are expected to be derivable from the
-- definitions by elementary natural-number arithmetic, and can be turned
-- into theorems once their proofs are supplied.

axiom frac_lt_not_eq
  (q1 r1 q2 r2 : Nat)
  (hr1 : 0 < r1) (hr2 : 0 < r2)
  (hlt : frac_lt q1 r1 q2 r2 hr1 hr2)
  (heq : frac_eq q1 r1 q2 r2 hr1 hr2) : False


axiom frac_trans_eq_eq
  (q1 r1 q2 r2 q3 r3 : Nat)
  (hr1 : 0 < r1) (hr2 : 0 < r2) (hr3 : 0 < r3)
  (h1 : frac_eq q1 r1 q2 r2 hr1 hr2)
  (h2 : frac_eq q2 r2 q3 r3 hr2 hr3) :
  frac_eq q1 r1 q3 r3 hr1 hr3


axiom frac_trans_lt
  (q1 r1 q2 r2 q3 r3 : Nat)
  (hr1 : 0 < r1) (hr2 : 0 < r2) (hr3 : 0 < r3)
  (h1 : frac_lt q1 r1 q2 r2 hr1 hr2)
  (h2 : frac_lt q2 r2 q3 r3 hr2 hr3) :
  frac_lt q1 r1 q3 r3 hr1 hr3


axiom frac_trans_lt_eq
  (q1 r1 q2 r2 q3 r3 : Nat)
  (hr1 : 0 < r1) (hr2 : 0 < r2) (hr3 : 0 < r3)
  (h1 : frac_lt q1 r1 q2 r2 hr1 hr2)
  (h2 : frac_eq q2 r2 q3 r3 hr2 hr3) :
  frac_lt q1 r1 q3 r3 hr1 hr3


axiom frac_trans_eq_lt
  (q1 r1 q2 r2 q3 r3 : Nat)
  (hr1 : 0 < r1) (hr2 : 0 < r2) (hr3 : 0 < r3)
  (h1 : frac_eq q1 r1 q2 r2 hr1 hr2)
  (h2 : frac_lt q2 r2 q3 r3 hr2 hr3) :
  frac_lt q1 r1 q3 r3 hr1 hr3


axiom frac_eq_refl
  (q r : Nat)
  (hr : 0 < r) :
  frac_eq q r q r hr hr

-- This axiom asserts that the FR transition preserves the positivity of R.
-- It should be proved from the definition of `fr_step_raw` in later revisions.
axiom step_R_pos (Q R : Nat) (hRpos : 0 < R) :
  0 < (fr_step_raw Q R).R



-- [EN] Section 9: Step non-increasing and strict decreasing on equal case

theorem step_nonincreasing
  (Q R : Nat)
  (hQpos : 0 < Q)
  (hRpos : 0 < R)
  (hstepRpos : 0 < (fr_step_raw Q R).R) :
  (frac_lt (fr_step_raw Q R).Q (fr_step_raw Q R).R Q R hstepRpos hRpos)
  ∨ (frac_eq (fr_step_raw Q R).Q (fr_step_raw Q R).R Q R hstepRpos hRpos) := by
  have h_ct := case_tree Q R hRpos
  have h_main : (R % 2 = 1 → frac_lt (fr_step_raw Q R).Q (fr_step_raw Q R).R Q R hstepRpos hRpos)
    ∧ (R % 2 = 0 → ((Q % 2 = 0 → frac_eq (fr_step_raw Q R).Q (fr_step_raw Q R).R Q R hstepRpos hRpos)
        ∧ (¬ (Q % 2 = 0) → frac_lt (fr_step_raw Q R).Q (fr_step_raw Q R).R Q R hstepRpos hRpos)))
    := h_ct.2 hQpos
  by_cases hRodd : R % 2 = 1
  · left
    exact h_main.1 hRodd
  · have hReven : R % 2 = 0 := by omega
    have h_even_branch := h_main.2 hReven
    by_cases hQeven : Q % 2 = 0
    · right
      exact h_even_branch.1 hQeven
    · left
      exact h_even_branch.2 hQeven

theorem step_strictly_decreasing_on_eq_case
  (Q R : Nat)
  (hQpos : 0 < Q)
  (hRpos : 0 < R)
  (hstepRpos : 0 < (fr_step_raw Q R).R)
  (h_eq : frac_eq (fr_step_raw Q R).Q (fr_step_raw Q R).R Q R hstepRpos hRpos) :
  (fr_step_raw Q R).Q < Q := by
  have h_ct := case_tree Q R hRpos
  have h_main : (R % 2 = 1 → frac_lt (fr_step_raw Q R).Q (fr_step_raw Q R).R Q R hstepRpos hRpos)
    ∧ (R % 2 = 0 → ((Q % 2 = 0 → frac_eq (fr_step_raw Q R).Q (fr_step_raw Q R).R Q R hstepRpos hRpos)
        ∧ (¬ (Q % 2 = 0) → frac_lt (fr_step_raw Q R).Q (fr_step_raw Q R).R Q R hstepRpos hRpos)))
    := h_ct.2 hQpos
  by_cases hRodd : R % 2 = 1
  · have h_lt := h_main.1 hRodd
    have h_contra : False := frac_lt_not_eq _ _ _ _ hstepRpos hRpos h_lt h_eq
    exfalso
    exact h_contra
  · have hReven : R % 2 = 0 := by omega
    have h_even_branch := h_main.2 hReven
    by_cases hQeven : Q % 2 = 0
    · have hS : (fr_step_raw Q R).Q = Q / 2 := by
        rw [fr_step_raw, ite_eq_right hRodd, ite_eq_left hQeven] <;> rfl
      rw [hS]
      omega
    · have h_lt := h_even_branch.2 hQeven
      have h_contra : False := frac_lt_not_eq _ _ _ _ hstepRpos hRpos h_lt h_eq
      exfalso
      exact h_contra



-- [EN] Section 10: Whole orbit non-increasing in fraction Q/R

theorem orbit_noninc
  (f : Nat → FRState)
  (hstep : ∀ i, f (i + 1) = fr_step_raw (f i).Q (f i).R)
  (hstepRpos : ∀ q r : Nat, 0 < r → 0 < (fr_step_raw q r).R)
  (hall_pos : ∀ i, (f i).Q > 0 ∧ (f i).R > 0) :
  ∀ n : Nat,
    (frac_lt (f n).Q (f n).R (f 0).Q (f 0).R (hall_pos n).2 (hall_pos 0).2)
    ∨ (frac_eq (f n).Q (f n).R (f 0).Q (f 0).R (hall_pos n).2 (hall_pos 0).2) := by
  intro n
  induction n with
  | zero =>
    right
    exact frac_eq_refl (f 0).Q (f 0).R (hall_pos 0).2
  | succ n ih =>
    let s_n := f n
    let s_n1 := f (n + 1)
    have h_eq : s_n1 = fr_step_raw s_n.Q s_n.R := hstep n
    have hpos_n : 0 < s_n.Q ∧ 0 < s_n.R := hall_pos n
    have h_raw_pos : 0 < (fr_step_raw s_n.Q s_n.R).R := hstepRpos s_n.Q s_n.R hpos_n.2
    have hpos_n1 : 0 < s_n1.R := by
      rw [h_eq]
      exact h_raw_pos

    have h_raw_step :
      (frac_lt (fr_step_raw s_n.Q s_n.R).Q (fr_step_raw s_n.Q s_n.R).R s_n.Q s_n.R h_raw_pos hpos_n.2)
      ∨ (frac_eq (fr_step_raw s_n.Q s_n.R).Q (fr_step_raw s_n.Q s_n.R).R s_n.Q s_n.R h_raw_pos hpos_n.2)
      := step_nonincreasing s_n.Q s_n.R hpos_n.1 hpos_n.2 h_raw_pos

    have h_step :
      (frac_lt s_n1.Q s_n1.R s_n.Q s_n.R hpos_n1 hpos_n.2)
      ∨ (frac_eq s_n1.Q s_n1.R s_n.Q s_n.R hpos_n1 hpos_n.2) := by
      rcases h_raw_step with hL | hR
      · left
        simpa [h_eq] using hL
      · right
        simpa [h_eq] using hR

    rcases ih with h_ih_lt | h_ih_eq
    · -- s_n < f0
      rcases h_step with h_st_lt | h_st_eq
      · left
        exact frac_trans_lt s_n1.Q s_n1.R s_n.Q s_n.R (f 0).Q (f 0).R hpos_n1 hpos_n.2 (hall_pos 0).2 h_st_lt h_ih_lt
      · left
        exact frac_trans_eq_lt s_n1.Q s_n1.R s_n.Q s_n.R (f 0).Q (f 0).R hpos_n1 hpos_n.2 (hall_pos 0).2 h_st_eq h_ih_lt
    · -- s_n = f0
      rcases h_step with h_st_lt | h_st_eq
      · left
        exact frac_trans_lt_eq s_n1.Q s_n1.R s_n.Q s_n.R (f 0).Q (f 0).R hpos_n1 hpos_n.2 (hall_pos 0).2 h_st_lt h_ih_eq
      · right
        exact frac_trans_eq_eq s_n1.Q s_n1.R s_n.Q s_n.R (f 0).Q (f 0).R hpos_n1 hpos_n.2 (hall_pos 0).2 h_st_eq h_ih_eq



-- [EN] Section 11: Once a strict drop occurs, all later fractions stay strictly below initial

theorem after_drop_strictly_lt
  (f : Nat → FRState)
  (hstep : ∀ i, f (i + 1) = fr_step_raw (f i).Q (f i).R)
  (hstepRpos : ∀ q r : Nat, 0 < r → 0 < (fr_step_raw q r).R)
  (hall_pos : ∀ i, (f i).Q > 0 ∧ (f i).R > 0)
  (i : Nat)
  (h_drop : frac_lt (f (i + 1)).Q (f (i + 1)).R (f i).Q (f i).R
    (hall_pos (i + 1)).2 (hall_pos i).2) :
  ∀ m : Nat, i + 1 ≤ m →
    frac_lt (f m).Q (f m).R (f 0).Q (f 0).R (hall_pos m).2 (hall_pos 0).2 := by
  have P : ∀ m : Nat, (i + 1 ≤ m → frac_lt (f m).Q (f m).R (f 0).Q (f 0).R (hall_pos m).2 (hall_pos 0).2) := by
    intro m
    induction m with
    | zero =>
      intro hle
      exfalso
      omega
    | succ m ih =>
      intro hle
      by_cases h : i + 1 ≤ m
      · -- m ⇒ m+1
        have h_ih' : frac_lt (f m).Q (f m).R (f 0).Q (f 0).R (hall_pos m).2 (hall_pos 0).2 := ih h
        have h_step_m : (frac_lt (f (m + 1)).Q (f (m + 1)).R (f m).Q (f m).R (hall_pos (m + 1)).2 (hall_pos m).2)
                     ∨ (frac_eq (f (m + 1)).Q (f (m + 1)).R (f m).Q (f m).R (hall_pos (m + 1)).2 (hall_pos m).2) := by
          have h_raw : f (m + 1) = fr_step_raw (f m).Q (f m).R := hstep m
          have h_rawpos : 0 < (fr_step_raw (f m).Q (f m).R).R := hstepRpos (f m).Q (f m).R (hall_pos m).2
          have h_st := step_nonincreasing (f m).Q (f m).R (hall_pos m).1 (hall_pos m).2 h_rawpos
          simpa [h_raw] using h_st
        rcases h_step_m with hL | hE
        · exact frac_trans_lt (f (m + 1)).Q (f (m + 1)).R (f m).Q (f m).R (f 0).Q (f 0).R (hall_pos (m + 1)).2 (hall_pos m).2 (hall_pos 0).2 hL h_ih'
        · exact frac_trans_eq_lt (f (m + 1)).Q (f (m + 1)).R (f m).Q (f m).R (f 0).Q (f 0).R (hall_pos (m + 1)).2 (hall_pos m).2 (hall_pos 0).2 hE h_ih'
      · -- m < i+1， i+1 ≤ m+1 ⇒ m = i
        have hmi : m = i := by omega
        rw [hmi]
        have h_le_i : (frac_lt (f i).Q (f i).R (f 0).Q (f 0).R (hall_pos i).2 (hall_pos 0).2)
                   ∨ (frac_eq (f i).Q (f i).R (f 0).Q (f 0).R (hall_pos i).2 (hall_pos 0).2)
          := orbit_noninc f hstep hstepRpos hall_pos i
        rcases h_le_i with hLt | hEq
        · -- f i < f0, f(i+1) < f i
          exact frac_trans_lt (f (i + 1)).Q (f (i + 1)).R (f i).Q (f i).R (f 0).Q (f 0).R (hall_pos (i + 1)).2 (hall_pos i).2 (hall_pos 0).2 h_drop hLt
        · -- f i = f0, f(i+1) < f i
          exact frac_trans_lt_eq (f (i + 1)).Q (f (i + 1)).R (f i).Q (f i).R (f 0).Q (f 0).R (hall_pos (i + 1)).2 (hall_pos i).2 (hall_pos 0).2 h_drop hEq
  exact P



-- [EN] Section 12: Equality of state implies equality of fraction

theorem state_eq_gives_frac_eq
  (s t : FRState)
  (hst : s = t)
  (hs_pos : 0 < s.Q ∧ 0 < s.R)
  (ht_pos : 0 < t.Q ∧ 0 < t.R) :
  frac_eq s.Q s.R t.Q t.R hs_pos.2 ht_pos.2 := by
  subst t
  exact frac_eq_refl s.Q s.R hs_pos.2



-- [EN] Section 13: In a cycle, every single step must preserve fraction equality

theorem chain_all_eq
  (f : Nat → FRState)
  (k : Nat) (_hk : k > 0)
  (hstep : ∀ i, f (i + 1) = fr_step_raw (f i).Q (f i).R)
  (hstepRpos : ∀ q r : Nat, 0 < r → 0 < (fr_step_raw q r).R)
  (hall_pos : ∀ i, (f i).Q > 0 ∧ (f i).R > 0)
  (hcycle : f k = f 0) :
  ∀ i, i < k →
    frac_eq (f (i + 1)).Q (f (i + 1)).R (f i).Q (f i).R
      (hall_pos (i + 1)).2 (hall_pos i).2 := by
  intro i hi
  by_cases h : frac_eq (f (i + 1)).Q (f (i + 1)).R (f i).Q (f i).R
    (hall_pos (i + 1)).2 (hall_pos i).2
  · exact h
  · have hpos_i : 0 < (f i).Q ∧ 0 < (f i).R := hall_pos i
    have hpos_i1 : 0 < (f (i + 1)).R := (hall_pos (i + 1)).2
    have h_step : (frac_lt (f (i + 1)).Q (f (i + 1)).R (f i).Q (f i).R hpos_i1 hpos_i.2)
               ∨ (frac_eq (f (i + 1)).Q (f (i + 1)).R (f i).Q (f i).R hpos_i1 hpos_i.2) := by
      have h_raw : f (i + 1) = fr_step_raw (f i).Q (f i).R := hstep i
      have h_rawpos : 0 < (fr_step_raw (f i).Q (f i).R).R := hstepRpos (f i).Q (f i).R hpos_i.2
      have h_st := step_nonincreasing (f i).Q (f i).R hpos_i.1 hpos_i.2 h_rawpos
      simpa [h_raw] using h_st
    rcases h_step with hL | hE
    · have h_k_lt : frac_lt (f k).Q (f k).R (f 0).Q (f 0).R (hall_pos k).2 (hall_pos 0).2
        := after_drop_strictly_lt f hstep hstepRpos hall_pos i hL k (by omega)
      have h_frac_eq : frac_eq (f k).Q (f k).R (f 0).Q (f 0).R (hall_pos k).2 (hall_pos 0).2 :=
        state_eq_gives_frac_eq (f k) (f 0) hcycle (hall_pos k) (hall_pos 0)
      have h_contra : False := frac_lt_not_eq (f k).Q (f k).R (f 0).Q (f 0).R (hall_pos k).2 (hall_pos 0).2 h_k_lt h_frac_eq
      exfalso
      exact h_contra
    · contradiction



-- [EN] Section 14: All states along the cycle have the same fraction as the starting state

theorem cycle_all_frac_eq_initial
  (f : Nat → FRState)
  (k : Nat) (hk : k > 0)
  (hstep : ∀ i, f (i + 1) = fr_step_raw (f i).Q (f i).R)
  (hstepRpos : ∀ q r : Nat, 0 < r → 0 < (fr_step_raw q r).R)
  (hall_pos : ∀ i, (f i).Q > 0 ∧ (f i).R > 0)
  (hcycle : f k = f 0) :
  ∀ i, i < k → frac_eq (f i).Q (f i).R (f 0).Q (f 0).R
    (hall_pos i).2 (hall_pos 0).2 := by
  have h_chain : ∀ i, i < k → frac_eq (f (i + 1)).Q (f (i + 1)).R (f i).Q (f i).R
      (hall_pos (i + 1)).2 (hall_pos i).2 :=
    chain_all_eq f k hk hstep hstepRpos hall_pos hcycle
  intro i
  induction i with
  | zero =>
    intro _
    exact frac_eq_refl (f 0).Q (f 0).R (hall_pos 0).2
  | succ i ih =>
    intro h_lt_succ
    have h_lt : i < k := by omega
    have h_link : frac_eq (f (i + 1)).Q (f (i + 1)).R (f i).Q (f i).R
        (hall_pos (i + 1)).2 (hall_pos i).2 := h_chain i h_lt
    have h_ih' : frac_eq (f i).Q (f i).R (f 0).Q (f 0).R (hall_pos i).2 (hall_pos 0).2 := ih h_lt
    exact frac_trans_eq_eq
      (f (i + 1)).Q (f (i + 1)).R
      (f i).Q (f i).R
      (f 0).Q (f 0).R
      (hall_pos (i + 1)).2 (hall_pos i).2 (hall_pos 0).2
      h_link h_ih'



-- [EN] Section 15: Main theorem: no non-trivial cycle under all Q>0, R>0

theorem no_non_trivial_cycle
  (f : Nat → FRState)
  (k : Nat) (hk : k > 0)
  (hstep : ∀ i, f (i + 1) = fr_step_raw (f i).Q (f i).R)
  (hstepRpos : ∀ q r : Nat, 0 < r → 0 < (fr_step_raw q r).R)
  (hall_pos : ∀ i, (f i).Q > 0 ∧ (f i).R > 0)
  (hcycle : f k = f 0) :
  False := by
  have h_all_eq : ∀ i, i < k → frac_eq (f i).Q (f i).R (f 0).Q (f 0).R
      (hall_pos i).2 (hall_pos 0).2 :=
    cycle_all_frac_eq_initial f k hk hstep hstepRpos hall_pos hcycle
  have h_strict_decr : ∀ i, i < k → (f (i + 1)).Q < (f i).Q := by
    intro i hi
    let q := (f i).Q
    let r := (f i).R
    have hfi1 : f (i + 1) = fr_step_raw q r := hstep i
    have h_eq : frac_eq (f (i + 1)).Q (f (i + 1)).R q r
        (hall_pos (i + 1)).2 (hall_pos i).2 :=
      chain_all_eq f k hk hstep hstepRpos hall_pos hcycle i hi
    have h_eq' : frac_eq (fr_step_raw q r).Q (fr_step_raw q r).R q r
        (hstepRpos q r (hall_pos i).2) (hall_pos i).2 := by
      have hQ : (f (i + 1)).Q = (fr_step_raw q r).Q := by rw [hfi1]
      have hR : (f (i + 1)).R = (fr_step_raw q r).R := by rw [hfi1]
      simpa [hQ, hR] using h_eq
    have h_goal : (f (i + 1)).Q < (f i).Q := by
      have h1 : (f (i + 1)).Q = (fr_step_raw q r).Q := by rw [hfi1]
      have h2 : (f i).Q = q := rfl
      rw [h1, h2]
      exact step_strictly_decreasing_on_eq_case q r (hall_pos i).1 (hall_pos i).2
        (hstepRpos q r (hall_pos i).2) h_eq'
    exact h_goal

  have h_ind : ∀ t, t ≤ k → (0 < t → (f t).Q < (f 0).Q) := by
    intro t
    induction t with
    | zero =>
      intro hle hpos
      exfalso
      have h : ¬ (0 < 0) := by decide
      exact h hpos
    | succ t ih =>
      intro hle hpos
      have hlt : t < k := Nat.lt_of_succ_le hle
      have hstep' : (f (t + 1)).Q < (f t).Q := h_strict_decr t hlt
      by_cases h0 : t = 0
      · subst h0
        exact hstep'
      · have hpos_t : 0 < t := Nat.pos_of_ne_zero h0
        have hle_t : t ≤ k := Nat.le_of_succ_le hle
        have hih : (f t).Q < (f 0).Q := ih hle_t hpos_t
        exact Nat.lt_trans hstep' hih

  have h_main : ∀ t, 0 < t → t ≤ k → (f t).Q < (f 0).Q := by
    intro t hpos hle
    exact h_ind t hle hpos

  have h_k_lt : (f k).Q < (f 0).Q := h_main k hk (Nat.le_refl k)
  have h_eqQ : (f k).Q = (f 0).Q := by rw [hcycle]
  have h_contra : ¬ ((f k).Q < (f 0).Q) := by
    rw [h_eqQ]
    <;> simp
  exact h_contra h_k_lt
