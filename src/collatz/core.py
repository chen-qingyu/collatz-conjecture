"""Collatz 3x+1 映射的核心函数。

记号按 3x+1 / Collatz 文献惯例统一：

    n        起始种子（正整数）
    T        Collatz 映射：T(n) = n / 2（n 偶），3n + 1（n 奇）
    k        迭代次数（步数）
    a_k      T^k(n)，特别地 a_0 = n

注意："3x+1" 里的 x 是映射的哑变量，不用作起始种子符号。

除 T 与轨迹外，这里还有加速映射、仿射状态、残类统计、广义 qx+1 与逆映射等工具函数。
"""

# 逆映射：m = 3n+1 且 n 为奇数，当且仅当 m ≡ 4 (mod 6)
_ODD_BRANCH_MOD = 6
_ODD_BRANCH_REMAINDER = 4


def _check_seed(n: int) -> None:
    if n < 1:
        raise ValueError(f"种子 n 必须是正整数，收到 {n}")


# T 是 3x+1 文献惯例里的映射记号，改小写反而难认
def T(n: int) -> int:  # noqa: N802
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
        m = max(m, n)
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


def record_points(values: list[int], *, start: int = 1) -> list[tuple[int, int]]:
    """连续种子 ``start``, ``start + 1``, ... 的指标序列里，取严格递增的记录点。

    返回 ``[(种子, 指标), ...]``；与历史最好成绩打平不算记录。
    """
    points: list[tuple[int, int]] = []
    best = -1
    for offset, value in enumerate(values):
        if value > best:
            best = value
            points.append((start + offset, value))
    return points


def two_adic_val(n: int) -> int:
    """2 进赋值 v₂(n)：n 的素因子分解里 2 的指数。

    约定 v₂(0) = 0，与 Lean 层 `Collatz.Parity.twoAdicVal` 的口径一致。
    """
    if n < 0:
        raise ValueError(f"v₂ 只对非负整数定义，收到 {n}")
    v = 0
    while n and n % 2 == 0:
        n //= 2
        v += 1
    return v


def accelerate(n: int) -> int:
    """加速映射：奇数 n 走一步 3n+1 后，连续除掉所有因子 2，即 (3n+1)/2^ν。"""
    _check_seed(n)
    if n % 2 == 0:
        raise ValueError(f"加速映射只对奇数定义，收到偶数 {n}")
    m = 3 * n + 1
    return m // 2 ** two_adic_val(m)


def accelerated_trajectory(n: int) -> list[int]:
    """加速轨迹：从奇数 n 出发反复用 accelerate，直到 1；步数等于奇数步数。"""
    _check_seed(n)
    if n % 2 == 0:
        raise ValueError(f"加速轨迹只对奇数定义，收到偶数 {n}")
    seq = [n]
    while seq[-1] != 1:
        seq.append(accelerate(seq[-1]))
    return seq


def parity_stats(n: int) -> tuple[int, int, int]:
    """奇偶向量的统计：(奇数步数, 偶数步数, 最长连续折半次数)。"""
    vector = parity_vector(n)
    odd = sum(vector)
    longest = run = 0
    for bit in vector:
        run = 0 if bit else run + 1
        longest = max(longest, run)
    return odd, len(vector) - odd, longest


def affine_state(n: int, k: int) -> tuple[int, int, int]:
    """走 k 步后的仿射状态 (a, b, den)：满足 a_k · 2^den = 3^a · n + b。

    与 Lean 层 `Collatz.Parity.affState` 一致：奇数步只更新 a、b，偶数步只累加 den。
    """
    _check_seed(n)
    if k < 0:
        raise ValueError(f"步数 k 必须非负，收到 {k}")
    a = b = den = 0
    m = n
    for _ in range(k):
        if m % 2:
            a += 1
            b = 3 * b + 2**den
            m = 3 * m + 1
        else:
            den += 1
            m //= 2
    return a, b, den


def residue_stopping_times(k: int) -> dict[int, int]:
    """mod 2^k 下每个奇残类 r 的停时（代表元取 r + 2^k，避开 1 这个特例）。"""
    if k < 1:
        raise ValueError(f"k 必须为正整数，收到 {k}")
    base = 1 << k
    return {r: stopping_time(r + base) for r in range(1, base, 2)}


def terras_failures(hi: int, *, shifts: int = 3) -> list[tuple[int, int]]:
    """检查 Terras 同余性：a(n) = d 时，n + t·2^d（t = 1..shifts）的停时仍为 d。

    只看奇数 n ≥ 3（偶数与 n = 1 是平凡情形）。返回违反的 (n, d) 列表；
    空列表表示 hi 以内没发现反例（数值验证，不是证明）。
    """
    _check_seed(hi)
    if shifts < 1:
        raise ValueError(f"shifts 必须为正整数，收到 {shifts}")
    failures: list[tuple[int, int]] = []
    for n in range(3, hi + 1, 2):
        d = stopping_time(n)
        step = 1 << d
        if any(stopping_time(n + t * step) != d for t in range(1, shifts + 1)):
            failures.append((n, d))
    return failures


def reverse_preimages(m: int) -> list[int]:
    """所有满足 T(n) = m 的 n > 0：n = 2m，以及 m ≡ 4 (mod 6) 时的 (m-1)/3。"""
    _check_seed(m)
    out = [2 * m]
    if m % _ODD_BRANCH_MOD == _ODD_BRANCH_REMAINDER:
        out.append((m - 1) // 3)
    return out


def reverse_tree(limit: int) -> dict[int, int]:
    """从 1 出发沿逆映射做 BFS，只保留 ≤ limit 的数。

    返回 `{n: 深度}`，深度 d 满足 T^d(n) = 1，也就是 n 的总停时。
    """
    _check_seed(limit)
    depths = {1: 0}
    frontier = [1]
    depth = 0
    while frontier:
        depth += 1
        nxt: list[int] = []
        for m in frontier:
            for n in reverse_preimages(m):
                if n <= limit and n not in depths:
                    depths[n] = depth
                    nxt.append(n)
        frontier = nxt
    return depths


def qx_map(n: int, q: int) -> int:
    """广义 Collatz 映射：T_q(n) = n/2（偶），q·n+1（奇）。"""
    _check_seed(n)
    if q < 1:
        raise ValueError(f"q 必须是正整数，收到 {q}")
    return n // 2 if n % 2 == 0 else q * n + 1


def qx_trajectory(n: int, q: int, *, max_steps: int = 10_000) -> tuple[list[int], int | None]:
    """T_q 轨迹，直到出现重复值或 max_steps 用尽。

    返回 `(轨迹, 循环起点下标)`；下标为 None 表示没在 max_steps 内进入循环。
    循环从 `seq[cycle_start]` 开始，长度 `len(seq) - cycle_start`。
    """
    _check_seed(n)
    if max_steps < 0:
        raise ValueError(f"max_steps 必须非负，收到 {max_steps}")
    seen = {n: 0}
    seq = [n]
    for step in range(1, max_steps + 1):
        m = qx_map(seq[-1], q)
        if m in seen:
            return seq, seen[m]
        seen[m] = step
        seq.append(m)
    return seq, None
