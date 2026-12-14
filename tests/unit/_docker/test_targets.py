"""Private docker target failure test mixins.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import tests
from tests import FlextTestsDocker

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextTestsDockerTargets:
    """Docker target failure tests."""

    @staticmethod
    def test_execute_requires_target_config(
        docker_manager: FlextTestsDocker,
    ) -> None:
        """Test execute fails fast when no DSL target has been configured."""
        result = docker_manager.execute()
        _ = tests.u.Tests.assert_failure(result)
        tests.tm.that(result.error, has="Docker target not configured")

    @staticmethod
    def test_execute_rejects_stack_only_target(tmp_path: Path) -> None:
        """Test execute rejects stack targets without inspection container."""
        manager = FlextTestsDocker.stack(
            "docker-compose.stack.yml",
            target=tests.m.Tests.ContainerConfig(host=tests.c.LOOPBACK_IP, port=25432),
            repository_root=tmp_path,
        )
        result = manager.execute()
        _ = tests.u.Tests.assert_failure(result)
        tests.tm.that(result.error, has="no inspection container")

    @staticmethod
    def test_up_requires_target_config(docker_manager: FlextTestsDocker) -> None:
        """Test up fails fast when no DSL target has been configured."""
        result = docker_manager.up()
        _ = tests.u.Tests.assert_failure(result)
        tests.tm.that(result.error, has="Docker target not configured")

    @staticmethod
    def test_down_requires_target_config(
        docker_manager: FlextTestsDocker,
    ) -> None:
        """Test down fails fast when no DSL target has been configured."""
        result = docker_manager.down()
        _ = tests.u.Tests.assert_failure(result)
        tests.tm.that(result.error, has="Docker target not configured")

    @staticmethod
    def test_ready_requires_target_config(
        docker_manager: FlextTestsDocker,
    ) -> None:
        """Test ready fails fast when no DSL target has been configured."""
        result = docker_manager.ready()
        _ = tests.u.Tests.assert_failure(result)
        tests.tm.that(result.error, has="Docker target not configured")

    @staticmethod
    def test_ready_uses_target_config_port(tmp_path: Path) -> None:
        """Test ready uses the configured target host and port."""
        manager = FlextTestsDocker.stack(
            "docker-compose.stack.yml",
            target=tests.m.Tests.ContainerConfig(
                container_name="stack-main",
                service="stack-main",
                port=59999,
            ),
            repository_root=tmp_path,
        )
        result = manager.ready(max_wait=1)
        _ = tests.u.Tests.assert_failure(result)
        tests.tm.that(result.error or "", has="not ready")
