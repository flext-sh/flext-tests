"""Behavioral tests for the FlextTestsDocker public DSL contract.

The DSL contract needs no Docker daemon: configuration resolution and the
error paths of an unconfigured target. The lifecycle against a real daemon is
covered by ``test_docker_lifecycle.py``.

Every assertion targets observable public behavior: the ``r[T]`` outcome of
fallible operations, the public model state of the configured target, the
public fields of the returned container info, and the exceptions the public
factory promises. No private attribute, collaborator spying, or internal
patching is used.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path

import flext_infra

import tests
from flext_tests import FlextTestsDocker
from tests import c, tm


class TestsFlextTestsDockerIntegration:
    """Public DSL contract of ``FlextTestsDocker`` (``FlextTestsDocker``)."""

    @staticmethod
    def _repository_root() -> Path:
        return Path(__file__).resolve().parents[2]

    # ------------------------------------------------------------------
    # Pure DSL-contract behavior (no Docker daemon required)
    # ------------------------------------------------------------------

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "container_name", sorted(c.Tests.SHARED_CONTAINERS)
    )
    def test_shared_resolves_target_config_from_shared_catalog(
        container_name: str,
        tmp_path: Path,
    ) -> None:
        """``FlextTestsDocker.shared``.

        Maps a catalog entry onto the public target config.
        """
        settings = c.Tests.SHARED_CONTAINERS[container_name]
        root = tmp_path / "flext-docker-contract"

        docker = FlextTestsDocker.shared(container_name, repository_root=root)

        target = tm.not_none(docker.target_config)
        tm.that(target.container_name, eq=container_name)
        tm.that(target.service, eq=settings["service"])
        tm.that(target.port, eq=settings["port"])
        tm.that(target.host, eq=settings["host"])

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "container_name", sorted(c.Tests.SHARED_CONTAINERS)
    )
    def test_shared_resolves_compose_file_from_packaged_assets(
        container_name: str,
        tmp_path: Path,
    ) -> None:
        """Catalog compose files resolve from the packaged assets, not the checkout."""
        settings = c.Tests.SHARED_CONTAINERS[container_name]
        workspace = tmp_path / "workspace"
        standalone = tmp_path / "standalone"

        resolved = [
            tm.not_none(
                tm.not_none(
                    FlextTestsDocker.shared(
                        container_name,
                        repository_root=root,
                    ).target_config,
                ).compose_file,
            )
            for root in (workspace, standalone)
        ]

        expected = tests.u.Tests.docker_shared_assets_dir() / str(
            settings["compose_file"]
        )
        tm.ok(expected.is_absolute())
        tm.that(resolved, eq=[expected, expected])

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "marker", ["ldap", "oracle"]
    )
    def test_shared_service_compose_file_ships_with_flext_tests(marker: str) -> None:
        """The LDAP and Oracle shared services resolve to a shipped compose file."""
        container_name = c.Tests.CONNECTIVITY_MARKER_CONTAINERS[marker]

        target = tm.not_none(FlextTestsDocker.shared(container_name).target_config)

        tm.ok(tm.not_none(target.compose_file).is_file())

    @staticmethod
    def test_shared_rejects_unknown_container_with_value_error(
        tmp_path: Path,
    ) -> None:
        """An unknown shared name is a caller contract error, not a silent value."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="Unknown shared container: not-a-name"
        ):
            FlextTestsDocker.shared(
                "not-a-name",
                repository_root=tmp_path / "flext-docker-contract",
            )

    @staticmethod
    def test_compose_resolves_relative_file_against_repository_root(
        tmp_path: Path,
    ) -> None:
        """``FlextTestsDocker.compose``.

        Anchors a relative compose file to the workspace root.
        """
        root = tmp_path / "flext-docker-contract"

        target = tm.not_none(
            FlextTestsDocker.compose(
                "docker/custom.yml",
                repository_root=root,
            ).target_config,
        )
        tm.that(target.compose_file, eq=root / "docker" / "custom.yml")

    @staticmethod
    def test_sibling_compose_files_use_distinct_projects(tmp_path: Path) -> None:
        """Each declared target binds to its own project name.

        Two consumers' ``docker-compose.yml`` share a file name; their declared
        container names keep them in distinct projects, so one consumer's
        ``up`` never removes the other's container. A target declaring no name
        falls back to its file name.
        """
        projects = [
            tests.u.Tests.docker_compose_project(
                tm.not_none(
                    FlextTestsDocker.compose(
                        tmp_path / consumer / "docker-compose.yml",
                        target=tests.m.Tests.ContainerConfig(
                            container_name=f"{consumer}_DB.test"
                        ),
                        repository_root=tmp_path,
                    ).target_config,
                ),
            )
            for consumer in ("first", "second")
        ]
        tm.that(projects, eq=["first_db-test", "second_db-test"])
        unnamed = tm.not_none(
            FlextTestsDocker.compose(
                tmp_path / "docker" / "docker-compose.openldap.yml",
                repository_root=tmp_path,
            ).target_config,
        )
        tm.that(
            tests.u.Tests.docker_compose_project(unnamed),
            eq="docker-compose-openldap",
        )
        explicit = tests.m.Tests.ContainerConfig(
            project_name="_Team_Stack.v2/x y", container_name="ignored"
        )
        tm.that(tests.u.Tests.docker_compose_project(explicit), eq="team_stack-v2-x-y")

    @staticmethod
    def test_compose_preserves_absolute_file_unchanged(tmp_path: Path) -> None:
        """An absolute compose file is used verbatim by ``FlextTestsDocker.compose``."""
        absolute = tmp_path / "stacks" / "custom.yml"

        target = tm.not_none(
            FlextTestsDocker.compose(
                absolute,
                repository_root=tmp_path / "flext-docker-contract",
            ).target_config,
        )
        tm.that(target.compose_file, eq=absolute)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        c.ContextScope.OPERATION,
        ["execute", "up", "down", "ready"],
        ids=["execute", "up", "down", "ready"],
    )
    def test_unconfigured_target_fails_with_guidance(
        operation: str,
        tmp_path: Path,
    ) -> None:
        """Every DSL verb reports a failure result when no target is configured."""
        docker = FlextTestsDocker(repository_root=tmp_path / "flext-docker-contract")

        result = getattr(docker, operation)()

        tm.fail(result)
        tm.that(result.error, none=False)
        tm.that(result.error, has="not configured")

    @staticmethod
    def test_execute_reports_failure_for_stack_without_inspection_container(
        tmp_path: Path,
    ) -> None:
        """A compose-only target (no container name) cannot be inspected by execute."""
        config = tests.m.Tests.ContainerConfig(compose_file=tmp_path / "stack.yml")
        docker = FlextTestsDocker(
            repository_root=tmp_path / "flext-docker-contract",
            target_config=config,
        )

        result = docker.execute()

        tm.fail(result)
        tm.that(result.error, none=False)
        tm.that(result.error, has="no inspection container")
