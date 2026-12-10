"""Private docker operation test mixins.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import socket
from pathlib import Path

from docker import DockerClient

from tests import FlextTestsDocker, c, m, tm, u


class TestsFlextTestsDockerOperations:
    """Docker operation tests."""

    @staticmethod
    @c.Tests.MARK.docker
    @c.Tests.MARK.parametrize("via_host", [False, True])
    def test_gate_endpoint_and_sdk_client_reach_the_same_daemon(
        docker_host: str, *, via_host: bool
    ) -> None:
        """The gate's endpoint and ``DockerClient.from_env`` agree on the daemon."""
        overrides = {c.Tests.DOCKER_HOST_VARIABLE: docker_host} if via_host else {}
        cleared = () if via_host else (c.Tests.DOCKER_HOST_VARIABLE,)
        with u.Tests.env_vars_context(overrides, vars_to_clear=cleared):
            endpoint = tm.ok(u.Tests.docker_endpoint())
            client = tm.ok(u.Tests.docker_sdk_client())
        direct = DockerClient(base_url=endpoint)
        try:
            tm.that(client.info()["ID"], eq=direct.info()["ID"])
        finally:
            client.close()
            direct.close()

    @staticmethod
    def test_claim_fails_loud_when_the_daemon_cannot_inspect(tmp_path: Path) -> None:
        """A claim that cannot inspect never guesses, and writes no marker."""
        name = "flext-claim-unreachable"
        docker = FlextTestsDocker.compose(
            "docker-compose.yml",
            target=m.Tests.ContainerConfig(container_name=name, service="web"),
            repository_root=tmp_path,
            state_dir=tmp_path / "state",
        )
        with socket.socket() as closed_endpoint:
            closed_endpoint.bind((c.LOOPBACK_IP, 0))
            port = closed_endpoint.getsockname()[1]
            with (
                u.Tests.env_vars_context(
                    {c.Tests.DOCKER_HOST_VARIABLE: f"tcp://{c.LOOPBACK_IP}:{port}"},
                    vars_to_clear=("DOCKER_TLS_VERIFY", "DOCKER_CERT_PATH"),
                ),
                u.Tests.raises(ValueError, match="Ping Docker"),
                docker.claim(),
            ):
                pass
        marker = u.Tests.docker_owned_marker_file(tmp_path / "state", name)
        tm.that(marker.exists(), eq=False)

    @staticmethod
    def test_compose_down_returns_flext_result(
        docker_manager: FlextTestsDocker,
    ) -> None:
        """Test compose_down failure behavior for missing compose file."""
        result = docker_manager.compose_down("missing-compose.yml")
        tm.fail(result, has="Compose file does not exist")

    @staticmethod
    def test_fetch_container_info_not_found(
        docker_manager: FlextTestsDocker,
    ) -> None:
        """Test fetching container info returns a failure result when unavailable."""
        result = docker_manager.fetch_container_info("nonexistent_container")
        _ = u.Tests.assert_failure(result)
        tm.that(result.error, is_=str)

    @staticmethod
    def test_wait_for_port_ready_immediate(
        docker_manager: FlextTestsDocker,
    ) -> None:
        """Test wait_for_port_ready fails closed quickly for unavailable port."""
        result = docker_manager.wait_for_port_ready(c.LOOPBACK_IP, 59999, max_wait=1)
        _ = u.Tests.assert_failure(result)
        tm.that(result.error or "", has="not ready")

    @staticmethod
    def test_default_state_dir_is_host_scoped() -> None:
        """Without an explicit directory the records live in the host directory."""
        host_dir = Path.home().joinpath(*c.Tests.DOCKER_STATE_DIR_PARTS)
        tm.that(u.Tests.docker_state_dir(), eq=host_dir)
        tm.that(FlextTestsDocker().state_dir, eq=host_dir)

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
        tm.that(shared.state_dir, eq=state_dir)
        tm.that(composed.state_dir, eq=state_dir)

    @staticmethod
    def test_default_repository_root() -> None:
        """Test default repository_root is cwd."""
        manager = FlextTestsDocker()
        tm.that(manager.repository_root, eq=Path.cwd())

    @staticmethod
    def test_custom_repository_root(tmp_path: Path) -> None:
        """Test custom repository_root."""
        manager = FlextTestsDocker(repository_root=tmp_path)
        tm.that(manager.repository_root, eq=tmp_path)
