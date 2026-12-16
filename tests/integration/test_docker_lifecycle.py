"""The health-aware Docker lifecycle against a real Docker daemon.

Every test binds its own compose project (a random token), keeps the host
records under ``tmp_path`` and removes its project on teardown. The ``docker``
marker runs them only when the untracked ``.env`` names ``DOCKER_HOST`` and that
daemon answers; otherwise the shared applicability owner skips them as an unmet
prerequisite, and CI deselects them.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import multiprocessing
import secrets
import time
from multiprocessing.queues import Queue
from pathlib import Path
from typing import TYPE_CHECKING

import flext_infra

import tests
from flext_tests import FlextTestsDocker
from tests import c, u

if TYPE_CHECKING:
    from collections.abc import Generator


if TYPE_CHECKING:
    from tests import p


pytestmark = [
    flext_infra.FlextInfraTestRunner.nodes.mark.docker,
    flext_infra.FlextInfraTestRunner.nodes.mark.integration,
    flext_infra.FlextInfraTestRunner.nodes.mark.slow,
]


class TestsFlextTestsDockerLifecycle:
    """Create once, reuse while sealed and healthy, recreate when stale."""

    CREATION_VARIABLE = "FLEXT_TESTS_LIFECYCLE_VALUE"

    @staticmethod
    def _compose_file() -> Path:
        return (
            Path(__file__).resolve().parents[1]
            / "fixtures"
            / "docker"
            / "lifecycle.compose.yml"
        )

    @staticmethod
    def _docker(
        project: str,
        state_dir: Path,
        *,
        service: str = "probe",
        compose_file: Path | None = None,
        startup_timeout: int = 20,
    ) -> FlextTestsDocker:
        compose_file = compose_file or TestsFlextTestsDockerLifecycle._compose_file()
        return FlextTestsDocker.compose(
            compose_file,
            target=tests.m.Tests.ContainerConfig(
                container_name=f"{project}-{service}-1",
                service=service,
                project_name=project,
                port=80 if service == "probe" else None,
                startup_timeout=startup_timeout,
                lock_timeout_seconds=float(startup_timeout),
            ),
            repository_root=Path(__file__).resolve().parents[2],
            state_dir=state_dir,
        )

    @staticmethod
    def _marker(marker_file: Path) -> p.Tests.ContainerInitializer:
        """Build an initializer appending the created container id to a file.

        Returns:
            The resulting ``p.Tests.ContainerInitializer``.

        """

        def append(info: p.Tests.ContainerInfo) -> p.Result[bool]:
            with marker_file.open("a", encoding="utf-8") as handle:
                _ = handle.write(f"{info.container_id}\n")
            return tests.r[bool].ok(value=True)

        return append

    @staticmethod
    def _await_health(
        docker: FlextTestsDocker,
        name: str,
        health: c.Tests.ContainerHealth,
    ) -> p.Tests.ContainerInfo:
        """Poll Docker until the container reports ``health`` (bounded).

        Returns:
            The resulting ``m.Tests.ContainerInfo``.

        """
        deadline = time.monotonic() + 15
        while True:
            info = tests.tm.ok(docker.fetch_container_info(name))
            if info.health == health or time.monotonic() >= deadline:
                tests.tm.that(info.health, eq=health)
                return info
            time.sleep(c.Tests.DOCKER_HEALTH_POLL_SECONDS)

    @flext_infra.FlextInfraTestRunner.nodes.fixture
    def project(self, tmp_path: Path) -> Generator[str]:
        """Yield a fresh compose project whose containers and volumes are removed.

        Yields:
            The unique compose project name.

        """
        name = f"flext-tests-lc-{secrets.token_hex(4)}"
        yield name
        tests.tm.ok(self._docker(name, tmp_path / "teardown").down())

    def test_session_stops_only_after_last_claim_and_resumes_same_id(
        self, project: str, tmp_path: Path
    ) -> None:
        """Exercise native session release and reuse on a unique Compose project."""
        docker = self._docker(project, tmp_path)
        peer = self._docker(project, tmp_path)
        endpoint = tests.tm.ok(u.Tests.docker_endpoint(docker.repository_root))
        with docker.session() as first:
            with peer.session() as second:
                tests.tm.that(second.container_id, eq=first.container_id)
            active = tests.tm.ok(docker.fetch_container_info(first.name))
            tests.tm.that(active.status, eq=c.Tests.ContainerStatus.RUNNING)
        released = tests.tm.ok(docker.fetch_container_info(first.name))
        expected = (
            c.Tests.ContainerStatus.EXITED
            if endpoint.startswith("unix://")
            else c.Tests.ContainerStatus.RUNNING
        )
        tests.tm.that(released.status, eq=expected)
        with peer.session() as resumed:
            tests.tm.that(resumed.container_id, eq=first.container_id)
            tests.tm.that(resumed.status, eq=c.Tests.ContainerStatus.RUNNING)

    def test_session_preserves_preexisting_service(
        self, project: str, tmp_path: Path
    ) -> None:
        """A caller's service is still running after a borrowing session exits."""
        docker = self._docker(project, tmp_path)
        initial = tests.tm.ok(docker.execute())
        with docker.session() as borrowed:
            tests.tm.that(borrowed.container_id, eq=initial.container_id)
        current = tests.tm.ok(docker.fetch_container_info(initial.name))
        tests.tm.that(current.status, eq=c.Tests.ContainerStatus.RUNNING)

    def test_reuse_preserves_container_data(
        self,
        project: str,
        tmp_path: Path,
    ) -> None:
        """A second ensure reuses the container the first one created."""
        state_dir = tmp_path / "state"
        docker = self._docker(project, state_dir)
        created = tmp_path / "created.txt"
        first = tests.tm.ok(docker.execute(initializer=self._marker(created)))
        client = tests.tm.ok(docker.client)
        _ = client.containers.get(first.name).exec_run(["touch", "/sentinel"])
        second = tests.tm.ok(docker.execute(initializer=self._marker(created)))
        tests.tm.that(
            client.containers
            .get(first.name)
            .exec_run(["test", "-e", "/sentinel"])
            .exit_code,
            eq=0,
        )
        tests.tm.that(second.container_id, eq=first.container_id)
        tests.tm.that(created.read_text(encoding="utf-8").splitlines(), len=1)
        tests.tm.that(tests.tm.ok(docker.verify()).container_id, eq=first.container_id)
        tests.tm.that(tests.tm.ok(u.Tests.resolve_host_port(first, 80)), gt=0)

    def test_unhealthy_container_fails_without_recreation(
        self,
        project: str,
        tmp_path: Path,
    ) -> None:
        """A failing healthcheck remains a real failure and preserves existing data."""
        docker = self._docker(project, tmp_path / "state")
        first = tests.tm.ok(docker.execute())
        client = tests.tm.ok(docker.client)
        _ = client.containers.get(first.name).exec_run(["touch", "/unhealthy"])
        _ = self._await_health(docker, first.name, c.Tests.ContainerHealth.UNHEALTHY)
        tests.tm.fail(docker.verify(), code=c.Tests.DockerErrorCode.UNHEALTHY)
        tests.tm.fail(docker.execute(), code=c.Tests.DockerErrorCode.UNHEALTHY)
        tests.tm.that(
            tests.tm.ok(docker.fetch_container_info(first.name)).container_id,
            eq=first.container_id,
        )

    def test_changed_image_is_reported_without_recreation(
        self,
        project: str,
        tmp_path: Path,
    ) -> None:
        """Native declaration drift fails without replacing the data holder."""
        source = tmp_path / "lifecycle.compose.yml"
        source.write_text(
            self._compose_file().read_text(encoding="utf-8"), encoding="utf-8"
        )
        docker = self._docker(project, tmp_path / "state", compose_file=source)
        first = tests.tm.ok(docker.execute())
        source.write_text(
            source.read_text(encoding="utf-8").replace(
                "nginx:latest", "nginx:changed-declaration"
            ),
            encoding="utf-8",
        )
        tests.tm.fail(docker.verify(), has="image")
        tests.tm.fail(docker.execute(), has="image")
        tests.tm.that(
            tests.tm.ok(docker.fetch_container_info(first.name)).container_id,
            eq=first.container_id,
        )

    def test_creation_environment_reads_back_as_secret(
        self,
        project: str,
        tmp_path: Path,
    ) -> None:
        """Creation values reach the container and never stay on disk."""
        state_dir = tmp_path / "state"
        docker = self._docker(project, state_dir)
        value = secrets.token_hex(8)
        info = tests.tm.ok(
            docker.execute(
                creation_environment={self.CREATION_VARIABLE: tests.t.SecretStr(value)},
            ),
        )
        environment = tests.tm.ok(
            docker.fetch_container_environment(info.name, [self.CREATION_VARIABLE]),
        )
        tests.tm.that(environment[self.CREATION_VARIABLE].get_secret_value(), eq=value)
        tests.tm.that(
            list(state_dir.glob(f"*{c.Tests.DOCKER_ENV_FILE_SUFFIX}")), empty=True
        )
        tests.tm.ok(docker.verify(required_environment=[self.CREATION_VARIABLE]))
        tests.tm.fail(
            docker.verify(required_environment=["FLEXT_TESTS_ABSENT_KEY"]),
            code=c.Tests.DockerErrorCode.ENVIRONMENT_MISSING,
        )

    def test_verify_never_mutates(self, project: str, tmp_path: Path) -> None:
        """Verification reports state; it neither creates nor recreates."""
        state_dir = tmp_path / "state"
        docker = self._docker(project, state_dir)
        name = f"{project}-probe-1"
        tests.tm.fail(docker.verify(), code=c.Tests.DockerErrorCode.NOT_PROVISIONED)
        tests.tm.fail(
            docker.fetch_container_info(name),
            code=c.Tests.DockerErrorCode.NOT_PROVISIONED,
        )
        created = tests.tm.ok(docker.execute())
        tests.tm.that(
            tests.tm.ok(docker.verify()).container_id, eq=created.container_id
        )
        tests.tm.that(
            tests.tm.ok(docker.fetch_container_info(name)).container_id,
            eq=created.container_id,
        )

    @staticmethod
    def _ensure_in_child(
        project: str,
        state_dir: str,
        marker_file: str,
        results: Queue[str],
    ) -> None:
        """Process body of the concurrency test: one ensure, report its id."""
        docker = TestsFlextTestsDockerLifecycle._docker(project, Path(state_dir))
        ensured = docker.execute(
            initializer=TestsFlextTestsDockerLifecycle._marker(Path(marker_file)),
        )
        results.put(
            ensured.value.container_id
            if ensured.success
            else f"failure: {ensured.error}",
        )

    def test_concurrent_ensures_create_once(self, project: str, tmp_path: Path) -> None:
        """Two processes ensuring the same container create it exactly once."""
        state_dir = tmp_path / "state"
        created = tmp_path / "created.txt"
        context = multiprocessing.get_context("spawn")
        results: Queue[str] = context.Queue()
        workers = [
            context.Process(
                target=self._ensure_in_child,
                args=(project, str(state_dir), str(created), results),
            )
            for _ in range(2)
        ]
        for worker in workers:
            worker.start()
        reported = [results.get(timeout=25) for _ in workers]
        for worker in workers:
            worker.join(timeout=5)
            tests.tm.that(worker.exitcode, eq=0)
        tests.tm.that(reported[0], eq=reported[1])
        tests.tm.that(reported[0], lacks="failure")
        tests.tm.that(
            created.read_text(encoding="utf-8").splitlines(), eq=[reported[0]]
        )

    def test_never_healthy_service_fails_within_startup_timeout(
        self,
        project: str,
        tmp_path: Path,
    ) -> None:
        """A service that never turns healthy fails the ensure, unsealed."""
        state_dir = tmp_path / "state"
        docker = self._docker(
            project,
            state_dir,
            service="never-healthy",
            startup_timeout=5,
        )
        started = time.monotonic()
        tests.tm.fail(docker.execute())
        tests.tm.that(time.monotonic() - started, lt=20)
        observed = docker.fetch_container_info(f"{project}-never-healthy-1")
        tests.tm.that(observed.success, eq=True)
