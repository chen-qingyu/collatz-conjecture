/-
  正整数分数的交叉相乘比较。

  论文《FR (Function-of-R) Decoupling-by-Bisection Framework》
  （`papers/zenodo-25077247/FR_Collatz.lean`）把这组基本事实列成了 6 条 `axiom`：
  `frac_lt_not_eq`、`frac_eq_refl`、`frac_trans_eq_eq`、`frac_trans_lt`、
  `frac_trans_lt_eq`、`frac_trans_eq_lt`。这里全部给出证明，
  并把其中用不上的正性假设删掉了（每个定理只留必需的假设）。

  记 `q1/r1 ⋚ q2/r2` 指交叉相乘后的 `q1·r2 ⋚ q2·r1`；分母为正时与通常的
  有理数比较一致。
-/
module

public import Std

@[expose] public section

namespace Collatz

/-- 交叉相乘的严格序：`q1/r1 < q2/r2`。 -/
def fracLt (q1 r1 q2 r2 : Nat) : Prop := q1 * r2 < q2 * r1

/-- 交叉相乘的相等：`q1/r1 = q2/r2`。 -/
def fracEq (q1 r1 q2 r2 : Nat) : Prop := q1 * r2 = q2 * r1

/-- 严格序与相等不相容（论文的 `frac_lt_not_eq`）。 -/
theorem fracLt_not_fracEq {q1 r1 q2 r2 : Nat}
    (hlt : fracLt q1 r1 q2 r2) (heq : fracEq q1 r1 q2 r2) : False := by
  unfold fracLt fracEq at *
  omega

/-- 相等是自反的（论文的 `frac_eq_refl`）。 -/
theorem fracEq_refl (q r : Nat) : fracEq q r q r := rfl

/-- 相等的传递性（论文的 `frac_trans_eq_eq`，只需 `r2 > 0`）。 -/
theorem fracEq_trans {q1 r1 q2 r2 q3 r3 : Nat} (hr2 : 0 < r2)
    (h1 : fracEq q1 r1 q2 r2) (h2 : fracEq q2 r2 q3 r3) : fracEq q1 r1 q3 r3 := by
  unfold fracEq at *
  apply Nat.mul_right_cancel hr2
  calc
    q1 * r3 * r2 = q1 * r2 * r3 := by rw [Nat.mul_right_comm]
    _ = q2 * r1 * r3 := by rw [h1]
    _ = q2 * r3 * r1 := by rw [Nat.mul_right_comm]
    _ = q3 * r2 * r1 := by rw [h2]
    _ = q3 * r1 * r2 := by rw [Nat.mul_right_comm]

/-- 严格序的传递性（论文的 `frac_trans_lt`，只需 `r1 > 0` 与 `r3 > 0`）。 -/
theorem fracLt_trans {q1 r1 q2 r2 q3 r3 : Nat} (hr1 : 0 < r1) (hr3 : 0 < r3)
    (h1 : fracLt q1 r1 q2 r2) (h2 : fracLt q2 r2 q3 r3) : fracLt q1 r1 q3 r3 := by
  unfold fracLt at *
  apply Nat.lt_of_mul_lt_mul_right (a := r2)
  calc
    q1 * r3 * r2 = q1 * r2 * r3 := by rw [Nat.mul_right_comm]
    _ < q2 * r1 * r3 := Nat.mul_lt_mul_of_pos_right h1 hr3
    _ = q2 * r3 * r1 := by rw [Nat.mul_right_comm]
    _ < q3 * r2 * r1 := Nat.mul_lt_mul_of_pos_right h2 hr1
    _ = q3 * r1 * r2 := by rw [Nat.mul_right_comm]

/-- 先严格后相等的传递性（论文的 `frac_trans_lt_eq`，只需 `r3 > 0`）。 -/
theorem fracLt_trans_eq {q1 r1 q2 r2 q3 r3 : Nat} (hr3 : 0 < r3)
    (h1 : fracLt q1 r1 q2 r2) (h2 : fracEq q2 r2 q3 r3) : fracLt q1 r1 q3 r3 := by
  unfold fracLt fracEq at *
  apply Nat.lt_of_mul_lt_mul_right (a := r2)
  calc
    q1 * r3 * r2 = q1 * r2 * r3 := by rw [Nat.mul_right_comm]
    _ < q2 * r1 * r3 := Nat.mul_lt_mul_of_pos_right h1 hr3
    _ = q2 * r3 * r1 := by rw [Nat.mul_right_comm]
    _ = q3 * r2 * r1 := by rw [h2]
    _ = q3 * r1 * r2 := by rw [Nat.mul_right_comm]

/-- 先相等后严格的传递性（论文的 `frac_trans_eq_lt`，只需 `r1 > 0`）。 -/
theorem fracEq_trans_lt {q1 r1 q2 r2 q3 r3 : Nat} (hr1 : 0 < r1)
    (h1 : fracEq q1 r1 q2 r2) (h2 : fracLt q2 r2 q3 r3) : fracLt q1 r1 q3 r3 := by
  unfold fracLt fracEq at *
  apply Nat.lt_of_mul_lt_mul_right (a := r2)
  calc
    q1 * r3 * r2 = q1 * r2 * r3 := by rw [Nat.mul_right_comm]
    _ = q2 * r1 * r3 := by rw [h1]
    _ = q2 * r3 * r1 := by rw [Nat.mul_right_comm]
    _ < q3 * r2 * r1 := Nat.mul_lt_mul_of_pos_right h2 hr1
    _ = q3 * r1 * r2 := by rw [Nat.mul_right_comm]

end Collatz
