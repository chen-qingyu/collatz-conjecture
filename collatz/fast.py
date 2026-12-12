"""批量峰值的加速后端。

后端优先级：

1. ``c``     —— C 内核，首次使用时用本机 gcc 现场编译成 DLL/SO，经 ctypes 调用；
2. ``numpy`` —— NumPy 向量化逐轮推进所有种子；
3. ``python``—— 纯 Python 逐种子循环，只作对照/兜底。

三者结果完全一致，``peaks(..., engine=...)`` 可显式指定。
"""

import ctypes
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

__all__ = ["MAX_SAFE_SEED", "c_available", "available_engines", "peaks"]

# 3n+1 不溢出 uint64 的保守上界
MAX_SAFE_SEED = 10**18

_PKG = Path(__file__).resolve().parent
_SOURCE = _PKG / "_fast.c"
_BUILD = _PKG / "_build"

_c_lib: ctypes.CDLL | None = None
_c_checked = False


def _lib_path() -> Path:
    return _BUILD / ("_fast.dll" if sys.platform == "win32" else "_fast.so")


def _build_c() -> ctypes.CDLL | None:
    """按需编译并加载 C 内核；编译器缺失或编译失败时返回 None。"""
    global _c_lib, _c_checked
    if _c_checked:
        return _c_lib
    _c_checked = True

    gcc = shutil.which("gcc")
    if not gcc or not _SOURCE.exists():
        return None

    lib_path = _lib_path()
    up_to_date = lib_path.exists() and lib_path.stat().st_mtime >= _SOURCE.stat().st_mtime
    if not up_to_date:
        _BUILD.mkdir(exist_ok=True)
        cmd = [gcc, "-O3", "-shared", "-static-libgcc", "-o", str(lib_path), str(_SOURCE)]
        if sys.platform != "win32":
            cmd.insert(1, "-fPIC")
        try:
            subprocess.run(cmd, check=True, capture_output=True, timeout=120)
        except (OSError, subprocess.SubprocessError):
            return None

    try:
        lib = ctypes.CDLL(str(lib_path))
    except OSError:
        return None
    lib.peaks_u64.argtypes = [
        ctypes.POINTER(ctypes.c_uint64),
        ctypes.POINTER(ctypes.c_uint64),
        ctypes.c_size_t,
    ]
    lib.peaks_u64.restype = None
    _c_lib = lib
    return lib


def c_available() -> bool:
    """本机是否能编译并加载 C 内核。"""
    return _build_c() is not None


def available_engines() -> list[str]:
    engines = ["numpy", "python"]
    if c_available():
        engines.insert(0, "c")
    return engines


def _peak_python(n: int) -> int:
    m = n
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        if n > m:
            m = n
    return m


def _peaks_numpy(seeds: np.ndarray) -> np.ndarray:
    n = seeds.copy()
    m = seeds.copy()
    one = np.uint64(1)
    three = np.uint64(3)
    active = n != one
    while active.any():
        odd = active & ((n & one) == one)
        nxt = np.where(odd, three * n + one, n >> one)
        n = np.where(active, nxt, n)
        np.maximum(m, n, out=m)
        active = n != one
    return m


def peaks(seeds, *, engine: str = "auto") -> np.ndarray:
    """批量计算 peak(n) = max_k a_k，返回 uint64 数组。"""
    arr = np.asarray(seeds, dtype=np.uint64).reshape(-1)
    if arr.size and int(arr.max()) > MAX_SAFE_SEED:
        raise ValueError(f"种子需不超过 {MAX_SAFE_SEED:,}，收到 {int(arr.max()):,}")
    if arr.size == 0:
        return arr.copy()

    if engine == "auto":
        engine = "c" if c_available() else "numpy"

    if engine == "c":
        lib = _build_c()
        if lib is None:
            raise RuntimeError("C 后端不可用：未找到 gcc 或编译失败")
        arr = np.ascontiguousarray(arr)
        out = np.empty_like(arr)
        lib.peaks_u64(
            arr.ctypes.data_as(ctypes.POINTER(ctypes.c_uint64)),
            out.ctypes.data_as(ctypes.POINTER(ctypes.c_uint64)),
            ctypes.c_size_t(arr.size),
        )
    elif engine == "numpy":
        out = _peaks_numpy(arr)
    elif engine == "python":
        out = np.array([_peak_python(int(n)) for n in arr], dtype=np.uint64)
    else:
        raise ValueError(f"未知后端 {engine!r}，可选：auto / c / numpy / python")

    # uint64 回绕会让结果比种子还小，借此兜底检查溢出
    if np.any(out < arr):
        raise OverflowError("峰值超出 uint64 范围，请减小种子")
    return out
