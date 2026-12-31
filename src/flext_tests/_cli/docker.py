"""Spec-driven docker provisioning CLI for flext-tests.

`flext-tests docker ensure|verify|down --spec <yaml> --target <name>`:
provisioning runs OUTSIDE the pytest deadline (custom.mk pre-test hooks),
so container startup never consumes the timed test budget. The same YAML
spec feeds the in-session plugin — one SSOT.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from flext_tests import FlextTestsDocker, m, u

if TYPE_CHECKING:
    from collections.abc import Callable

    from flext_tests import p


class FlextTestsCliDocker:
    """Spec-driven docker provisioning CLI surface."""

    @staticmethod
    def load_spec(path: Path) -> p.Tests.ContainerSpec:
        """Parse one YAML spec document into the typed model (exits on failure).

        Returns:
            The resulting ``ContainerSpec``.

        Raises:
            SystemExit: If ``read.failure``; or if ``parsed.failure``; or if
                ``model_validate`` rejects the document.

        """
        encoded = (
            u.Cli
            .files_read_text(path)
            .flat_map(u.Cli.yaml_parse)
            .flat_map(lambda data: u.Cli.json_dumps(dict(data)))
        )
        if encoded.failure:
            raise SystemExit(encoded.error or "Could not read the Docker spec.")
        try:
            return m.Tests.ContainerSpec.model_validate_json(encoded.value)
        except m.ValidationError as exc:
            raise SystemExit(str(exc)) from exc

    @staticmethod
    def resolve_targets(
        spec: p.Tests.ContainerSpec,
        target: str | None,
    ) -> list[str]:
        """Resolve the requested target names (all when omitted).

        Returns:
            The resulting ``list[str]``.

        Raises:
            SystemExit: If ``target not in spec.containers``, with a message
                naming the declared targets.

        """
        if target is None:
            return list(spec.containers)
        if target not in spec.containers:
            u.Cli.emit_raw(
                f"Unknown target {target!r}; declared: {sorted(spec.containers)}\n",
                error=True,
            )
            raise SystemExit(1)
        return [target]

    @staticmethod
    def _report_failure(target: str, reason: str | None) -> None:
        """Write why one target failed to stderr."""
        u.Cli.emit_raw(f"{target}: {reason}\n", error=True)

    @staticmethod
    def _run_targets(
        path: Path,
        target: str | None,
        operation: Callable[
            [FlextTestsDocker],
            p.Result[p.Tests.ContainerInfo],
        ],
    ) -> int:
        """Apply one lifecycle operation to every resolved target.

        Returns:
            ``0`` when every operation succeeded, ``1`` otherwise.

        """
        spec = FlextTestsCliDocker.load_spec(path)
        exit_code = 0
        for name in FlextTestsCliDocker.resolve_targets(spec, target):
            config = spec.containers[name].model_copy(update={"container_name": name})
            manager = FlextTestsDocker(
                target_config=FlextTestsDocker.canonical_target_config(config),
                repository_root=Path.cwd(),
            )
            outcome = operation(manager)
            if outcome.failure:
                FlextTestsCliDocker._report_failure(name, outcome.error)
                exit_code = 1
        return exit_code

    @staticmethod
    def run_ensure(path: Path, target: str | None) -> int:
        """Prepare each explicitly requested service without replacing existing data.

        Returns:
            The resulting ``int``.

        """
        return FlextTestsCliDocker._run_targets(path, target, FlextTestsDocker.execute)

    @staticmethod
    def run_verify(path: Path, target: str | None) -> int:
        """Read-only verification of the native declaration and service readiness.

        Returns:
            The resulting ``int``.

        """
        return FlextTestsCliDocker._run_targets(path, target, FlextTestsDocker.verify)

    @staticmethod
    def run_down(path: Path, target: str | None) -> int:
        """Stop the compose projects of the requested targets.

        Returns:
            The resulting ``int``.

        """
        spec = FlextTestsCliDocker.load_spec(path)
        exit_code = 0
        for name in FlextTestsCliDocker.resolve_targets(spec, target):
            config = spec.containers[name]
            if config.compose_file is None:
                FlextTestsCliDocker._report_failure(name, "no compose_file declared")
                exit_code = 1
                continue
            manager = FlextTestsDocker(
                target_config=FlextTestsDocker.canonical_target_config(config),
                repository_root=Path.cwd(),
            )
            stopped = manager.compose_down(str(config.compose_file))
            if stopped.failure:
                FlextTestsCliDocker._report_failure(name, stopped.error)
                exit_code = 1
                continue
        return exit_code

    @staticmethod
    def main(argv: list[str] | None = None) -> int:
        """Entry point: flext-tests docker <verb> --spec <yaml> [--target <name>].

        Returns:
            The resulting ``int``.

        """
        args = list(sys.argv[1:] if argv is None else argv)
        verbs = {
            "ensure": FlextTestsCliDocker.run_ensure,
            "verify": FlextTestsCliDocker.run_verify,
            "down": FlextTestsCliDocker.run_down,
        }
        usage = (
            "Usage: flext-tests docker {ensure,verify,down} --spec <yaml> "
            "[--target <name>]\n"
        )
        if {"--help", "-h"}.intersection(args):
            u.Cli.emit_raw(usage)
            return 0
        minimum_args = 3  # docker <verb> --spec <path>
        if len(args) < minimum_args or args[0] != "docker" or args[1] not in verbs:
            u.Cli.emit_raw(usage, error=True)
            return 2
        spec_path: Path | None = None
        target: str | None = None
        rest = args[2:]
        index = 0
        while index < len(rest):
            if rest[index] == "--spec" and index + 1 < len(rest):
                spec_path = Path(rest[index + 1])
                index += 2
            elif rest[index] == "--target" and index + 1 < len(rest):
                target = rest[index + 1]
                index += 2
            else:
                u.Cli.emit_raw(usage, error=True)
                return 2
        if spec_path is None:
            u.Cli.emit_raw(usage, error=True)
            return 2
        return verbs[args[1]](spec_path, target)


__all__: list[str] = ["FlextTestsCliDocker"]
