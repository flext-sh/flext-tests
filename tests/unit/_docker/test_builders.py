"""Private docker builder test mixins.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path

import flext_infra

import tests
from tests import c


class TestsFlextTestsDockerBuilders:
    """Docker builder tests."""

    @staticmethod
    def test_container_spec_roundtrip_retains_typed_targets() -> None:
        """The public spec owns the same target contract the Docker DSL consumes."""
        target_name = "spec-target"
        target = tests.m.Tests.ContainerConfig(container_name=target_name)
        spec = tests.m.Tests.ContainerSpec(containers={target_name: target})
        restored = tests.m.Tests.ContainerSpec.model_validate_json(
            spec.model_dump_json()
        )
        manager = tests.FlextTestsDocker(
            target_config=tests.FlextTestsDocker.canonical_target_config(
                restored.containers[target_name]
            )
        )
        resolved = tests.tm.not_none(manager.target_config)
        tests.tm.that(resolved.model_dump(), eq=target.model_dump())

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("verb", "document", "target", "succeeds"),
        [
            ("ensure", "containers: {}\n", None, True),
            ("verify", "containers: {}\n", None, True),
            ("down", "containers: {}\n", None, True),
            ("down", "containers: {}\n", "missing-target", False),
            ("down", "containers: []\n", None, False),
            ("down", "containers: {spec-target: {}}\n", "spec-target", False),
        ],
    )
    def test_spec_cli_validates_and_resolves_targets_without_docker(
        tmp_path: Path,
        verb: str,
        document: str,
        target: str | None,
        *,
        succeeds: bool,
    ) -> None:
        """The shipped CLI parses specs and rejects invalid targets before Docker."""
        spec_path = tmp_path / "containers.yaml"
        _ = tests.tm.ok(tests.u.Cli.files_write_text(spec_path, document))
        arguments = ["flext-tests", "docker", verb, "--spec", str(spec_path)]
        if target is not None:
            arguments.extend(("--target", target))
        output = tests.tm.ok(
            tests.u.Cli.run(
                arguments, tests.m.Cli.RunRequest(check=False, cwd=tmp_path)
            )
        )
        expected = c.Cli.EXIT_CODE_SUCCESS if succeeds else c.Cli.EXIT_CODE_FAILURE
        diagnostic = (
            f"{arguments!r}: outcome={output.outcome!r}; "
            f"stdout={output.stdout!r}; stderr={output.stderr!r}"
        )
        tests.tm.that(output.outcome.timed_out, eq=False, msg=diagnostic)
        tests.tm.that(output.outcome.forwarded_signal, eq=None, msg=diagnostic)
        tests.tm.that(output.outcome.raw_return_code, eq=expected, msg=diagnostic)
        tests.tm.that(output.stderr, lacks="Traceback", msg=diagnostic)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_spec_cli_accepts_yaml_paths_before_teardown(tmp_path: Path) -> None:
        """A valid spec reaches teardown even when the Compose file is absent."""
        spec_path = tmp_path / "containers.yaml"
        _ = tests.tm.ok(
            tests.u.Cli.files_write_text(
                spec_path,
                "containers:\n  spec-target:\n    compose_file: missing-compose.yml\n",
            )
        )
        output = tests.tm.ok(
            tests.u.Cli.run(
                ["flext-tests", "docker", "down", "--spec", str(spec_path)],
                tests.m.Cli.RunRequest(check=False, cwd=tmp_path),
            )
        )
        tests.tm.that(output.outcome.raw_return_code, eq=c.Cli.EXIT_CODE_FAILURE)
        tests.tm.that(output.stderr, eq="")

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "container_name", sorted(c.Tests.SHARED_CONTAINERS)
    )
    def test_shared_builder_resolves_every_declared_container(
        container_name: str,
        tmp_path: Path,
    ) -> None:
        """shared() resolves each declared container from the constants SSOT."""
        declared = c.Tests.SHARED_CONTAINERS[container_name]
        manager = tests.FlextTestsDocker.shared(
            container_name, repository_root=tmp_path
        )
        target = tests.tm.not_none(manager.target_config)
        tests.tm.that(target.container_name, eq=container_name)
        tests.tm.that(
            target.compose_file,
            eq=tests.u.Tests.docker_shared_assets_dir() / str(declared["compose_file"]),
        )
        tests.tm.that(target.service, eq=declared["service"])
        tests.tm.that(target.port, eq=declared["port"])
        tests.tm.that(
            tests.u.Tests.docker_compose_project(target), eq=declared["project_name"]
        )

    @staticmethod
    def test_compose_builder_resolves_target_config(tmp_path: Path) -> None:
        """Test compose() builds a resolved explicit container target."""
        manager = tests.FlextTestsDocker.compose(
            "docker-compose.yml",
            target=tests.m.Tests.ContainerConfig(
                container_name="service-test",
                service="service-test",
                port=5432,
            ),
            repository_root=tmp_path,
        )
        target = tests.tm.not_none(manager.target_config)
        tests.tm.that(target.container_name, eq="service-test")
        tests.tm.that(target.compose_file, eq=tmp_path / "docker-compose.yml")
        tests.tm.that(target.port, eq=5432)

    @staticmethod
    def test_stack_builder_resolves_target_config(tmp_path: Path) -> None:
        """Test stack() builds a resolved explicit compose-stack target."""
        manager = tests.FlextTestsDocker.stack(
            "docker-compose.stack.yml",
            target=tests.m.Tests.ContainerConfig(
                container_name="stack-main",
                service="stack-main",
                port=3389,
            ),
            repository_root=tmp_path,
        )
        target = tests.tm.not_none(manager.target_config)
        tests.tm.that(target.container_name, eq="stack-main")
        tests.tm.that(target.compose_file, eq=tmp_path / "docker-compose.stack.yml")
        tests.tm.that(target.service, eq="stack-main")
        tests.tm.that(target.port, eq=3389)

    @staticmethod
    def test_stack_builder_allows_stack_only_target(tmp_path: Path) -> None:
        """Test stack() supports lifecycle-only stacks without inspection target."""
        manager = tests.FlextTestsDocker.stack(
            "docker-compose.stack.yml",
            target=tests.m.Tests.ContainerConfig(host=c.LOOPBACK_IP, port=25432),
            repository_root=tmp_path,
        )
        target = tests.tm.not_none(manager.target_config)
        tests.tm.that(target.container_name, eq=None)
        tests.tm.that(target.port, eq=25432)

    @staticmethod
    def test_resolve_shared_target_raises_on_unknown_container(
        tmp_path: Path,
    ) -> None:
        """Unknown shared containers fail loud against the real constants SSOT."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="Unknown shared container"
        ):
            tests.FlextTestsDocker.shared(
                "no-such-shared-container",
                repository_root=tmp_path,
            )
