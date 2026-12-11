"""Collatz 3x+1 映射的核心函数。

记号按 3x+1 / Collatz 文献惯例统一：

    n        起始种子（正整数）
    T        Collatz 映射：T(n) = n / 2（n 偶），3n + 1（n 奇）
    k        迭代次数（步数）
    a_k      T^k(n)，特别地 a_0 = n

注意："3x+1" 里的 x 是映射的哑变量，不用作起始种子符号。
"""

__all__ = [
    "T",
    "iterate",
    "trajectory",
    "peak",
    "total_stopping_time",
    "stopping_time",
    "parity_vector",
]


def _check_seed(n: int) -> None:
    if n < 1:
        raise ValueError(f"种子 n 必须是正整数，收到 {n}")


def T(n: int) -> int:
    """一次 Collatz 迭代。"""
    _check_seed(n)
    return n // 2 if n % 2 == 0 else 3 * n + 1


def iterate(n: int, k: int) -> int:
    """返回 a_k = T^k(n)，k ≥ 0；k 为步数，不是序列下标。"""
    _check_seed(n)
    if k < 0:
        raise ValueError(f"步数 k 必须非负，收到 {k}")
    for _ in range(k):
        n = T(n)
    return n


def trajectory(n: int, *, max_steps: int | None = None) -> list[int]:
    """返回 [a_0, a_1, ...]。

    默认一直迭代到首次出现 a_k = 1 为止（末项含 1）；
    给出 max_steps 时最多走 k = max_steps 步，末项可能不是 1。
    """
    _check_seed(n)
    if max_steps is not None and max_steps < 0:
        raise ValueError(f"max_steps 必须非负，收到 {max_steps}")
    seq = [n]
    while seq[-1] != 1 and (max_steps is None or len(seq) - 1 < max_steps):
        seq.append(T(seq[-1]))
    return seq


def peak(n: int) -> int:
    """序列峰值 max_k a_k，不保存整条轨迹。"""
    _check_seed(n)
    m = n
    while n != 1:
        n = T(n)
        if n > m:
            m = n
    return m


def total_stopping_time(n: int) -> int:
    """总停时：到达 1 所需的步数（total stopping time）。"""
    return len(trajectory(n)) - 1


def stopping_time(n: int) -> int:
    """停时：首次落到 n 以下的步数，即最小 k 使 a_k < n；n = 1 时约定为 0。"""
    _check_seed(n)
    if n == 1:
        return 0
    m, k = n, 0
    while True:
        m = T(m)
        k += 1
        if m < n:
            return k


def parity_vector(n: int) -> list[int]:
    """逐步奇偶性：a_k 为奇记 1、为偶记 0，长度为总停时。"""
    return [v % 2 for v in trajectory(n)[:-1]]
