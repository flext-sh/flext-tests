"""Behavior contract for the flext-tests command line.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path

from tests import main, tm, u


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
        """Both help options succeed and name every verb, after a command too."""
        for argv in (
            ("--help",),
            ("-h",),
            ("docker", "--help"),
            ("docker", "ensure", "-h"),
        ):
            exit_code, stdout, _ = self._run(*argv)
            tm.that(exit_code, eq=0)
            tm.that(stdout, has="docker {ensure,verify,down} --spec")

    def test_invalid_invocation_prints_usage_and_fails(self) -> None:
        """A missing or unknown command still exits 2, and says why."""
        for argv in ((), ("docker",), ("docker", "ensure"), ("unknown",)):
            exit_code, _, stderr = self._run(*argv)
            tm.that(exit_code, eq=2)
            tm.that(stderr, has="Usage: flext-tests")

    def test_unknown_target_names_the_declared_targets(self, tmp_path: Path) -> None:
        """An undeclared target still exits 1, and says which ones exist."""
        spec_path = tmp_path / "containers.yaml"
        _ = tm.ok(
            u.Cli.files_write_text(spec_path, "containers: {spec-target: {}}\n"),
        )
        exit_code, _, stderr = self._run(
            "docker", "down", "--spec", str(spec_path), "--target", "missing-target"
        )
        tm.that(exit_code, eq=1)
        tm.that(stderr, has="missing-target")
        tm.that(stderr, has="spec-target")

    def test_failed_operation_names_the_target_and_the_reason(
        self, tmp_path: Path
    ) -> None:
        """A failed verb exits 1 and says which target failed, and why."""
        spec_path = tmp_path / "containers.yaml"
        _ = tm.ok(
            u.Cli.files_write_text(spec_path, "containers: {spec-target: {}}\n"),
        )
        for verb in ("ensure", "verify", "down"):
            exit_code, _, stderr = self._run("docker", verb, "--spec", str(spec_path))
            tm.that(exit_code, eq=1)
            tm.that(stderr, has="spec-target: ")
