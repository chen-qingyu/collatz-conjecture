"""命令行入口：命令注册表与分派。

子命令按主题分在三个模块里，各自导出 ``COMMANDS``：

- ``basic``：stats / peaks / trajectory（单种子与两张基础图）
- ``analysis``：records / hist / stripes / residues（区间统计与图 3~5）
- ``explore``：accel / random / tree / qx（探索类小工具）

新增命令只需在对应模块里加一个 ``Command``，无需改这里的分派逻辑。
"""

import argparse

from .analysis import COMMANDS as ANALYSIS_COMMANDS
from .basic import COMMANDS as BASIC_COMMANDS
from .explore import COMMANDS as EXPLORE_COMMANDS

__all__ = ["main"]

_COMMANDS = [*BASIC_COMMANDS, *ANALYSIS_COMMANDS, *EXPLORE_COMMANDS]
_BY_NAME = {command.name: command for command in _COMMANDS}


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="collatz", description="Collatz 3x+1 探索")
    sub = parser.add_subparsers(dest="cmd")
    for command in _COMMANDS:
        handler = sub.add_parser(command.name, help=command.help_text)
        command.add_parser(handler)
    return parser


def main(argv: list[str] | None = None) -> None:
    parser = _build_parser()
    args = parser.parse_args(argv)
    if args.cmd is None:
        args = parser.parse_args(["stats"])  # 无子命令时等价于 `collatz stats 27`
    _BY_NAME[args.cmd].run(parser, args)
