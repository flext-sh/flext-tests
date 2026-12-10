"""Session teardown through the installed plugin against a real Docker daemon.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Callable, Generator
from pathlib import Path
from uuid import uuid4

from tests import FlextTestsDocker, c, m, p, t, tm, u

pytest_plugins = ["pytester"]

_CONFTEST = """
import os
import signal
import threading
import time
from pathlib import Path

import pytest

from flext_tests import FlextTestsDocker, c, m, u


@pytest.fixture(scope="session")
def web(pytestconfig):
    plugin = pytestconfig.pluginmanager.get_plugin(c.Tests.CAPABILITY_PLUGIN_MODULE)
    docker = FlextTestsDocker.compose(
        Path(os.environ["FLEXT_TEARDOWN_COMPOSE"]),
        target=m.Tests.ContainerConfig(
            container_name=os.environ["FLEXT_TEARDOWN_NAME"],
            service="web",
        ),
        repository_root=Path.cwd(),
        state_dir=Path(os.environ["FLEXT_TEARDOWN_STATE"]),
    )
    proof = os.environ.get("FLEXT_TEARDOWN_INTERRUPT_PROOF")
    if proof:
        threading.Thread(target=_interrupt_inside_up, args=(docker, Path(proof)),
                         daemon=True).start()
    return plugin.provision(docker).unwrap()


def _interrupt_inside_up(docker, proof):
    # Sync point: the container exists while its creation is still pending,
    # so compose up is still waiting on the never-healthy service.
    name = docker.target_config.container_name
    marker = u.Tests.docker_owned_marker_file(docker.state_dir, name)
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        pending = (
            marker.is_file()
            and marker.read_text() == c.Tests.DOCKER_CREATION_PENDING
        )
        if pending and docker.fetch_container_info(name).success:
            proof.write_text("interrupted inside compose up")
            os.kill(os.getpid(), signal.SIGINT)
            return
        time.sleep(0.2)
"""

_ENDINGS = {
    "passed": "assert web.container_id",
    "failed": "assert not web.container_id",
    "interrupted": "raise KeyboardInterrupt",
    "down_fails": "Path(os.environ['FLEXT_TEARDOWN_COMPOSE']).unlink()",
    "interrupted_in_creation": "pass",
}


class TestsFlextTestsDockerSessionTeardown:
    """The plugin removes the project its session created, however it ends.

    The inner session runs in-process, against an image already on the host
    whose container is killed at once (``stop_signal: SIGKILL``): the test
    pays only for one creation and one removal.
    """

    @u.Tests.fixture
    @staticmethod
    def sandbox(
        pytester: t.Tests.Pytester, docker_host: str
    ) -> Generator[tuple[t.Tests.Pytester, FlextTestsDocker, str]]:
        """Provide the sandbox, its compose target and the container name.

        The target's removal runs in this fixture's teardown, which pytest
        also runs after a pytest-timeout interrupted the test, so neither the
        container nor its project network outlives the test.

        Yields:
            The sandbox, the manager of its compose target and the name.

        """
        name = f"flext-teardown-{uuid4().hex[:12]}"
        compose_file = pytester.path / "docker-compose.yml"
        docker = FlextTestsDocker.compose(
            compose_file,
            target=m.Tests.ContainerConfig(container_name=name, service="web"),
            repository_root=pytester.path,
            state_dir=pytester.path / "state",
        )
        with u.Tests.env_vars_context({c.Tests.DOCKER_HOST_VARIABLE: docker_host}):
            TestsFlextTestsDockerSessionTeardown._declare(compose_file, name)
            try:
                yield pytester, docker, name
            finally:
                # The inner test may have deleted the file to force a failure.
                TestsFlextTestsDockerSessionTeardown._declare(compose_file, name)
                _ = docker.down()

    @staticmethod
    def _declare(compose_file: Path, name: str, *, healthy: bool = True) -> None:
        # An unhealthy service keeps ``up --wait`` blocked after the
        # container exists, so an interrupt lands inside creation.
        health = (
            ""
            if healthy
            else "    healthcheck:\n      test: [CMD, 'false']\n"
            "      interval: 1s\n      retries: 60\n"
        )
        _ = compose_file.write_text(
            "services:\n  web:\n    image: nginx:alpine\n"
            f"    container_name: {name}\n    stop_signal: SIGKILL\n{health}",
            encoding="utf-8",
        )

    @staticmethod
    def _run(
        sandbox: tuple[t.Tests.Pytester, FlextTestsDocker, str], ending: str
    ) -> t.Tests.RunResult:
        pytester, _, name = sandbox
        in_creation = ending == "interrupted_in_creation"
        if in_creation:
            TestsFlextTestsDockerSessionTeardown._declare(
                pytester.path / "docker-compose.yml", name, healthy=False
            )
        pytester.makepyprojecttoml(
            "[tool.pytest.ini_options]\n"
            'markers = ["docker: needs the daemon"]\n'
            'asyncio_default_fixture_loop_scope = "function"\n'
        )
        pytester.makeconftest(_CONFTEST)
        pytester.makepyfile(
            test_inner=(
                "import os\nfrom pathlib import Path\nimport pytest\n"
                "@pytest.mark.docker\n"
                f"def test_inner(web):\n    {_ENDINGS[ending]}\n"
            ),
        )
        with u.Tests.env_vars_context({
            "FLEXT_TEARDOWN_COMPOSE": str(pytester.path / "docker-compose.yml"),
            "FLEXT_TEARDOWN_NAME": name,
            "FLEXT_TEARDOWN_STATE": str(pytester.path / "state"),
            "FLEXT_TEARDOWN_INTERRUPT_PROOF": (
                str(pytester.path / "interrupt-proof") if in_creation else ""
            ),
        }):
            # The outer pytest-timeout owns the alarm; the inner session
            # must not install or cancel its own.
            args = (
                "-p",
                "no:flext_tests_enforcement",
                "-p",
                "no:cacheprovider",
                "-p",
                "no:xdist",
                "-p",
                "no:randomly",
                "-p",
                "no:timeout",
                "test_inner.py",
            )
            if ending in {"interrupted", "interrupted_in_creation"}:
                # An in-process KeyboardInterrupt would end the outer session.
                return u.Tests.pytest_subprocess(pytester, *args)
            return pytester.runpytest(*args)

    @staticmethod
    def _gone(docker: FlextTestsDocker, name: str) -> bool:
        info = docker.fetch_container_info(name)
        return (
            info.failure and info.error_code == c.Tests.DockerErrorCode.NOT_PROVISIONED
        )

    @staticmethod
    @c.Tests.MARK.slow
    @c.Tests.MARK.docker
    @c.Tests.MARK.parametrize(
        ("ending", "exit_code"),
        [
            ("passed", 0),
            ("failed", 1),
            ("interrupted", 2),
            ("interrupted_in_creation", 2),
        ],
    )
    def test_session_end_removes_the_created_project(
        sandbox: tuple[t.Tests.Pytester, FlextTestsDocker, str],
        project_containers: Callable[[p.Tests.ContainerConfig], list[str]],
        ending: str,
        exit_code: int,
    ) -> None:
        """Pass, failure and interrupts (also inside ``up``) leave nothing behind."""
        result = TestsFlextTestsDockerSessionTeardown._run(sandbox, ending)
        pytester, docker, name = sandbox
        tm.that(int(result.ret), eq=exit_code)
        tm.that(TestsFlextTestsDockerSessionTeardown._gone(docker, name), eq=True)
        marker = u.Tests.docker_owned_marker_file(pytester.path / "state", name)
        tm.that(marker.exists(), eq=False)
        tm.that(project_containers(tm.not_none(docker.target_config)), eq=[])
        if ending == "interrupted_in_creation":
            proof = pytester.path / "interrupt-proof"
            tm.that(
                proof.read_text(encoding="utf-8"), eq="interrupted inside compose up"
            )

    @staticmethod
    @c.Tests.MARK.slow
    @c.Tests.MARK.docker
    def test_failed_removal_warns_and_keeps_the_session_green(
        sandbox: tuple[t.Tests.Pytester, FlextTestsDocker, str],
    ) -> None:
        """A failing ``down()`` prints the warning line and the run exits 0."""
        result = TestsFlextTestsDockerSessionTeardown._run(sandbox, "down_fails")
        _, docker, name = sandbox
        tm.that(int(result.ret), eq=0)
        result.stdout.fnmatch_lines([
            f"flext-tests: could not remove compose project {name}: *"
        ])
        tm.that(TestsFlextTestsDockerSessionTeardown._gone(docker, name), eq=False)
