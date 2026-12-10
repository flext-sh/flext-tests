"""Compose project release test mixins against a real Docker daemon.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from tests import FlextTestsDocker, c, m, tm, u


class TestsFlextTestsDockerRelease:
    """The last session out removes only the container a session created.

    Each test starts its container once and removes it once.
    """

    @staticmethod
    def _service(tmp_path: Path) -> tuple[FlextTestsDocker, str]:
        name = f"flext-release-{uuid4().hex[:12]}"
        compose_file = tmp_path / "docker-compose.yml"
        _ = compose_file.write_text(
            "services:\n  web:\n    image: nginx:alpine\n"
            f"    container_name: {name}\n    stop_grace_period: 1s\n",
            encoding="utf-8",
        )
        docker = FlextTestsDocker.compose(
            compose_file,
            target=m.Tests.ContainerConfig(container_name=name, service="web"),
            repository_root=tmp_path,
            state_dir=tmp_path / "state",
        )
        return docker, name

    @staticmethod
    def _present(docker: FlextTestsDocker, name: str) -> bool:
        info = docker.fetch_container_info(name)
        if info.failure:
            tm.that(info.error_code, eq=c.Tests.DockerErrorCode.NOT_PROVISIONED)
        return info.success

    @staticmethod
    @c.Tests.MARK.slow
    @c.Tests.MARK.docker
    def test_last_session_out_removes_the_project_it_created(
        tmp_path: Path,
    ) -> None:
        """A release under another claim keeps it; the last one removes it."""
        first, name = TestsFlextTestsDockerRelease._service(tmp_path)
        second = FlextTestsDocker.compose(
            tmp_path / "docker-compose.yml",
            target=first.target_config,
            repository_root=tmp_path,
            state_dir=tmp_path / "state",
        )
        present = TestsFlextTestsDockerRelease._present
        try:
            with first.claim():
                _ = tm.ok(first.execute())
                with second.claim():
                    pass
                tm.ok(second.release(), eq=c.Tests.MSG_DOCKER_STILL_CLAIMED)
                tm.that(present(first, name), eq=True)
            _ = tm.ok(first.release())
            tm.that(present(first, name), eq=False)
        finally:
            if present(first, name):
                _ = first.down()

    @staticmethod
    @c.Tests.MARK.slow
    @c.Tests.MARK.docker
    def test_a_project_found_running_is_never_removed(tmp_path: Path) -> None:
        """An operator's container survives release, even under a stale marker."""
        docker, name = TestsFlextTestsDockerRelease._service(tmp_path)
        marker = u.Tests.docker_owned_marker_file(tmp_path / "state", name)
        try:
            _ = tm.ok(docker.up())
            # A marker left by a killed session that created an earlier
            # container of the same name must not authorize this removal.
            marker.parent.mkdir(parents=True, exist_ok=True)
            _ = marker.write_text("stale-container-id", encoding="utf-8")
            with docker.claim():
                pass
            tm.ok(docker.release(), eq=c.Tests.MSG_DOCKER_NOT_SESSION_CREATED)
            tm.that(TestsFlextTestsDockerRelease._present(docker, name), eq=True)
            tm.that(marker.exists(), eq=False)
        finally:
            _ = docker.down()
