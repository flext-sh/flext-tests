"""Behavior contract for the flext-tests command line.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_tests.cli import main
from tests import tm, u


class TestsFlextTestsCli:
    """Exit codes and usage text of the docker command."""

    @staticmethod
    def _run(*argv: str) -> tuple[int, str, str]:
        output = u.Tests.cli_in_process(
            lambda args: main(list(args)),
            argv,
        )
        return output.exit_code, output.stdout, output.stderr

    def test_help_prints_usage_and_succeeds(self) -> None:
        """Both help options succeed and name every verb."""
        for option in ("--help", "-h"):
            exit_code, stdout, _ = self._run(option)
            tm.that(exit_code, eq=0)
            tm.that(stdout, has="docker {ensure,verify,down} --spec")

    def test_invalid_invocation_prints_usage_and_fails(self) -> None:
        """A missing or unknown command still exits 2, and says why."""
        for argv in ((), ("docker",), ("docker", "ensure"), ("unknown",)):
            exit_code, _, stderr = self._run(*argv)
            tm.that(exit_code, eq=2)
            tm.that(stderr, has="Usage: flext-tests")
