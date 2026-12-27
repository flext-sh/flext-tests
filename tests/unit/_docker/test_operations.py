"""Private docker operation test mixins.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path

import tests
from tests import FlextTestsDocker


class TestsFlextTestsDockerOperations:
    """Docker operation tests."""

    @staticmethod
    def test_compose_down_returns_flext_result(
        docker_manager: FlextTestsDocker,
    ) -> None:
        """Test compose_down failure behavior for missing compose file."""
        result = docker_manager.compose_down("missing-compose.yml")
        tests.tm.fail(result, has="Compose file does not exist")

    @staticmethod
    def test_fetch_container_info_not_found(
        docker_manager: FlextTestsDocker,
    ) -> None:
        """Test fetching container info returns a failure result when unavailable."""
        result = docker_manager.fetch_container_info("nonexistent_container")
        _ = tests.u.Tests.assert_failure(result)
        tests.tm.that(result.error, is_=str)

    @staticmethod
    def test_wait_for_port_ready_immediate(
        docker_manager: FlextTestsDocker,
    ) -> None:
        """Test wait_for_port_ready fails closed quickly for unavailable port."""
        result = docker_manager.wait_for_port_ready(
            tests.c.LOOPBACK_IP, 59999, max_wait=1
        )
        _ = tests.u.Tests.assert_failure(result)
        tests.tm.that(result.error or "", has="not ready")

    @staticmethod
    def test_default_state_dir_is_host_scoped() -> None:
        """Without an explicit directory the records live in the host directory."""
        host_dir = tests.FlextTestsSettings.fetch_global().shared_root.joinpath(
            *tests.c.Tests.DOCKER_STATE_DIR_PARTS
        )
        tests.tm.that(tests.u.Tests.docker_state_dir(), eq=host_dir)
        tests.tm.that(FlextTestsDocker().state_dir, eq=host_dir)

    @staticmethod
    def test_builders_bind_the_given_state_dir(tmp_path: Path) -> None:
        """Every builder carries an explicit state directory to the facade."""
        state_dir = tmp_path / "state"
        shared = FlextTestsDocker.shared(
            "flext-openldap-test",
            repository_root=tmp_path,
            state_dir=state_dir,
        )
        composed = FlextTestsDocker.compose(
            "docker-compose.yml",
            repository_root=tmp_path,
            state_dir=state_dir,
        )
        tests.tm.that(shared.state_dir, eq=state_dir)
        tests.tm.that(composed.state_dir, eq=state_dir)

    @staticmethod
    def test_default_repository_root() -> None:
        """Test default repository_root is cwd."""
        manager = FlextTestsDocker()
        tests.tm.that(manager.repository_root, eq=Path.cwd())

    @staticmethod
    def test_custom_repository_root(tmp_path: Path) -> None:
        """Test custom repository_root."""
        manager = FlextTestsDocker(repository_root=tmp_path)
        tests.tm.that(manager.repository_root, eq=tmp_path)
