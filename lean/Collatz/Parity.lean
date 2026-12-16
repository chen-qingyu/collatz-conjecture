/-
  第一阶段 + 第二阶段：奇偶向量、2 进赋值与仿射形式。

  - `parityVector`：前 k 步出发数的奇偶性；
  - `twoAdicVal`：2 进赋值 v₂，并证明它是"最大的 2 的幂指数"；
  - `accelerate`：加速映射 n ↦ (3n+1) / 2^v；
  - `affState` / `affineForm`：奇偶向量决定前 i 步的仿射形式
      a_i · 2^k = 3^a · n + b，
    其中 a 是奇数步数、k 是已经除掉的 2 的个数、b 只依赖奇偶向量。
-/
module

public import Std
public import Collatz.Util
public import Collatz.Orbit

@[expose] public section

namespace Collatz

/-! ## 奇偶向量 -/

/-- 单个数一步出发时的奇偶性（`true` 表示奇数）。 -/
def parity (n : Nat) : Bool := decide (n % 2 = 1)

/-- 奇偶向量：`p_i = parity (orbit n i)`，长度 k。 -/
def parityVector (n : Nat) (k : Nat) : List Bool :=
  (List.range k).map fun i => parity (orbit n i)

@[simp] theorem parityVector_zero (n : Nat) : parityVector n 0 = [] := by
  simp [parityVector]

theorem parityVector_length (n k : Nat) : (parityVector n k).length = k := by
  simp [parityVector]

theorem parityVector_succ (n k : Nat) :
    parityVector n (k + 1) = parityVector n k ++ [parity (orbit n k)] := by
  have hk : k + 1 = k.succ := rfl
  rw [hk, parityVector, parityVector, List.range_succ]
  simp

/-- 前 k 步中出发数为奇数的次数。 -/
def oddCount (n k : Nat) : Nat := List.count true (parityVector n k)

@[simp] theorem oddCount_zero (n : Nat) : oddCount n 0 = 0 := by
  simp [oddCount]

/-! ## 2 进赋值与加速映射 -/

/-- `2^(n+1) ∤ n`：这是下面搜索的燃料见证（n < 2^n < 2^(n+1)）。 -/
theorem two_pow_succ_not_dvd {n : Nat} (hn : 0 < n) : ¬ (2 ^ (n + 1) ∣ n) := by
  intro h
  have hle : 2 ^ (n + 1) ≤ n := Nat.le_of_dvd hn h
  have hlt : n < 2 ^ n := Nat.lt_two_pow_self
  have hle2 : 2 ^ n ≤ 2 ^ (n + 1) := by
    rw [Nat.pow_succ]
    have := Nat.two_pow_pos n
    omega
  omega

/-- 2 进赋值 v₂(n)：满足 `2^v ∣ n` 的最大 v（约定 v₂(0) = 0）。

实现：找最小的 k 使 `2^(k+1) ∤ n`，该 k 即为 v₂(n)。
燃料 `n + 2` 足够：k = n 时 `2^(n+1) ∤ n`。 -/
def twoAdicVal (n : Nat) : Nat :=
  if n = 0 then 0
  else search (fun k => ¬ (2 ^ (k + 1) ∣ n)) (n + 2) 0

@[simp] theorem twoAdicVal_zero : twoAdicVal 0 = 0 := by
  rw [twoAdicVal, ite_eq_left rfl]

/-- v₂ 的下界：`2^v ∣ n`。 -/
theorem twoAdicVal_dvd {n : Nat} (hn : n ≠ 0) : 2 ^ twoAdicVal n ∣ n := by
  have hpos : 0 < n := Nat.pos_of_ne_zero hn
  rw [twoAdicVal, ite_eq_right hn]
  by_cases h0 : search (fun k => ¬ (2 ^ (k + 1) ∣ n)) (n + 2) 0 = 0
  · rw [h0, Nat.pow_zero]
    exact Nat.one_dvd n
  · have hpos' : 0 < search (fun k => ¬ (2 ^ (k + 1) ∣ n)) (n + 2) 0 :=
      Nat.pos_of_ne_zero h0
    have hw : ∃ k, k < n + 2 ∧ ¬ (2 ^ (k + 1) ∣ n) :=
      ⟨n, by omega, two_pow_succ_not_dvd hpos⟩
    have hmin := search_min_zero (p := fun k => ¬ (2 ^ (k + 1) ∣ n)) (n + 2) hw
      (j := search (fun k => ¬ (2 ^ (k + 1) ∣ n)) (n + 2) 0 - 1) (by omega)
    have hnot : ¬ ¬ (2 ^ ((search (fun k => ¬ (2 ^ (k + 1) ∣ n)) (n + 2) 0 - 1) + 1) ∣ n) :=
      hmin
    have he : (search (fun k => ¬ (2 ^ (k + 1) ∣ n)) (n + 2) 0 - 1) + 1
        = search (fun k => ¬ (2 ^ (k + 1) ∣ n)) (n + 2) 0 := by omega
    rw [he] at hnot
    exact Classical.byContradiction hnot

/-- v₂ 的上界：`2^(v+1) ∤ n`。 -/
theorem twoAdicVal_not_dvd_succ {n : Nat} (hn : n ≠ 0) :
    ¬ (2 ^ (twoAdicVal n + 1) ∣ n) := by
  have hpos : 0 < n := Nat.pos_of_ne_zero hn
  rw [twoAdicVal, ite_eq_right hn]
  have hw : ∃ k, k < n + 2 ∧ ¬ (2 ^ (k + 1) ∣ n) :=
    ⟨n, by omega, two_pow_succ_not_dvd hpos⟩
  exact (search_spec_zero (p := fun k => ¬ (2 ^ (k + 1) ∣ n)) (n + 2) hw).1

/-- 加速映射：奇数 n 走一步 `3n+1`，再一次性除掉所有因子 2。 -/
def accelerate (n : Nat) : Nat := (3 * n + 1) / 2 ^ twoAdicVal (3 * n + 1)

/-- v₂ 的完整刻画：`2^v ∣ n` 且 `2^(v+1) ∤ n`。 -/
theorem twoAdicVal_spec {n : Nat} (hn : n ≠ 0) :
    (2 ^ twoAdicVal n ∣ n) ∧ ¬ (2 ^ (twoAdicVal n + 1) ∣ n) :=
  ⟨twoAdicVal_dvd hn, twoAdicVal_not_dvd_succ hn⟩

/-- 加速映射确实压缩了轨道：奇数 n 走一步 `3n+1` 后，连续除尽因子 2
恰好到达 `accelerate n`。 -/
theorem accelerate_orbit {n : Nat} (hn : n % 2 = 1) :
    orbit n (1 + twoAdicVal (3 * n + 1)) = accelerate n := by
  have hm : 3 * n + 1 ≠ 0 := by omega
  rw [orbit_add, orbit_one, T_odd (by omega)]
  exact orbit_div_pow_two (3 * n + 1) (twoAdicVal (3 * n + 1)) (twoAdicVal_dvd hm)

/-! ## 仿射形式（第二阶段） -/

/-- 仿射状态：`a` 是奇数步数、`b` 是偏移、`k` 是已经除掉的 2 的个数。 -/
structure AffState where
  a : Nat
  b : Nat
  k : Nat

/-- 处理一步：奇数位 `3x+1`（不除 2，只更新偏移），
偶数位 `x/2`（把因子 2 的个数加一）。 -/
def affStep (s : AffState) (odd : Bool) : AffState :=
  match odd with
  | true => { a := s.a + 1, b := 3 * s.b + 2 ^ s.k, k := s.k }
  | false => { a := s.a, b := s.b, k := s.k + 1 }

/-- 沿轨道前 i 步累积的仿射状态；只依赖 n 的前 i 位奇偶向量。 -/
def affState (n : Nat) : Nat → AffState
  | 0 => { a := 0, b := 0, k := 0 }
  | i + 1 => affStep (affState n i) (parity (orbit n i))

/-- 奇数步的算术：`v` 变 `3v+1` 时不除 2，偏移更新为 `3b + 2^k`。 -/
theorem affOddStep (a b k v n : Nat) (h : v * 2 ^ k = 3 ^ a * n + b) :
    (3 * v + 1) * 2 ^ k = 3 ^ (a + 1) * n + (3 * b + 2 ^ k) := by
  calc
    (3 * v + 1) * 2 ^ k = 3 * (v * 2 ^ k) + 2 ^ k := by
      rw [Nat.add_mul, Nat.mul_assoc, Nat.one_mul]
    _ = 3 * (3 ^ a * n + b) + 2 ^ k := by rw [h]
    _ = 3 * (3 ^ a * n) + 3 * b + 2 ^ k := by rw [Nat.mul_add]
    _ = (3 * 3 ^ a) * n + 3 * b + 2 ^ k := by rw [Nat.mul_assoc]
    _ = (3 ^ a * 3) * n + 3 * b + 2 ^ k := by rw [Nat.mul_comm 3 (3 ^ a)]
    _ = 3 ^ (a + 1) * n + (3 * b + 2 ^ k) := by
      rw [show a + 1 = a.succ from rfl, Nat.pow_succ]
      omega

/-- 偶数步的算术：`v` 变 `v/2` 时把因子 2 的个数加一。 -/
theorem affEvenStep (a b k v n : Nat) (hv : v % 2 = 0) (h : v * 2 ^ k = 3 ^ a * n + b) :
    (v / 2) * 2 ^ (k + 1) = 3 ^ a * n + b := by
  have hdiv : 2 * (v / 2) = v := by
    have := Nat.div_add_mod v 2
    omega
  rw [show k + 1 = k.succ from rfl, Nat.pow_succ]
  calc
    (v / 2) * (2 ^ k * 2) = 2 ^ k * ((v / 2) * 2) := by rw [Nat.mul_left_comm]
    _ = 2 ^ k * v := by rw [Nat.mul_comm (v / 2) 2, hdiv]
    _ = v * 2 ^ k := by rw [Nat.mul_comm (2 ^ k) v]
    _ = 3 ^ a * n + b := h

/-- **核心结构引理**：奇偶向量决定前 i 步的仿射形式
`a_i · 2^k = 3^a · n + b`，其中 `a` 是奇数步数、`k` 是已除掉的 2 的个数。 -/
theorem affState_spec (n i : Nat) :
    orbit n i * 2 ^ (affState n i).k =
      3 ^ (affState n i).a * n + (affState n i).b := by
  induction i with
  | zero => simp [affState]
  | succ i ih =>
    have hstep : affState n (i + 1) = affStep (affState n i) (parity (orbit n i)) := rfl
    rw [orbit_succ, hstep]
    cases hp : parity (orbit n i) with
    | false =>
      have heven : orbit n i % 2 = 0 := by
        simpa [parity] using hp
      rw [T_even heven]
      simp only [affStep]
      exact affEvenStep _ _ _ _ _ heven ih
    | true =>
      have hodd : orbit n i % 2 = 1 := by
        simpa [parity] using hp
      rw [T_odd (by omega)]
      simp only [affStep]
      exact affOddStep _ _ _ _ _ ih

/-- 每一步恰好消耗一步：奇数步数加已除掉的 2 的个数等于已走步数。 -/
theorem affState_step_count (n i : Nat) : (affState n i).a + (affState n i).k = i := by
  induction i with
  | zero => simp [affState]
  | succ i ih =>
    have hstep : affState n (i + 1) = affStep (affState n i) (parity (orbit n i)) := rfl
    rw [hstep]
    cases hp : parity (orbit n i) with
    | false =>
      simp only [affStep]
      omega
    | true =>
      simp only [affStep]
      omega

/-- 仿射形式的关系式：第 `steps` 步的值乘上 `2^den` 后等于 `3^a · n + b`。 -/
def AffineForm (n steps den a b : Nat) : Prop :=
  orbit n steps * 2 ^ den = 3 ^ a * n + b

/-- 奇偶向量给出的仿射形式。 -/
theorem affineForm_parityVector (n i : Nat) :
    AffineForm n i (affState n i).k (affState n i).a (affState n i).b :=
  affState_spec n i

/-! ## 编译期检查（小例子，只作回归用） -/

example : twoAdicVal 12 = 2 := by decide

example : twoAdicVal 8 = 3 := by decide

example : accelerate 3 = 5 := by decide

/-- 27 的前 5 步：奇、偶、奇、偶、偶。 -/
example : (affState 27 5).a = 2 := by decide

example : (affState 27 5).k = 3 := by decide

example : (affState 27 5).b = 5 := by decide

end Collatz
