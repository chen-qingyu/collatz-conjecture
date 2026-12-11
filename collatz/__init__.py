"""Collatz 3x+1 探索工具。"""

from .core import (
    T,
    iterate,
    parity_vector,
    peak,
    stopping_time,
    total_stopping_time,
    trajectory,
)

__all__ = [
    "T",
    "iterate",
    "parity_vector",
    "peak",
    "stopping_time",
    "total_stopping_time",
    "trajectory",
]

__version__ = "0.1.0"
