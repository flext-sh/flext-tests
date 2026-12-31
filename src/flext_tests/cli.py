"""CLI facade for flext-tests — thin transport adapter.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Never

from flext_cli import FlextCli

from flext_tests._cli import FlextTestsCliDocker


class FlextTestsCli(FlextCli):
    """Flext-tests CLI facade — extends flext-cli CLI."""


def main(argv: list[str] | None = None) -> Never:
    """Entry point: flext-tests docker <verb> --spec <yaml> [--target <name>].

    Args:
        argv: Arguments after the program name; ``sys.argv[1:]`` when omitted.

    Raises:
        SystemExit: Always.

    """
    raise SystemExit(FlextTestsCliDocker.main(argv))


__all__: tuple[str, ...] = ("FlextTestsCli", "main")
