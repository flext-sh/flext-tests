"""Session teardown through the installed plugin against a real Docker daemon.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Generator
from uuid import uuid4

from tests import FlextTestsDocker, c, m, t, tm, u

pytest_plugins = ["pytester"]

_CONFTEST = """
import os
from pathlib import Path

import pytest

from flext_tests import FlextTestsDocker, c, m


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
    return plugin.provision(docker).unwrap()
"""

_ENDINGS = {
    "passed": "assert web.container_id",
    "failed": "assert not web.container_id",
    "interrupted": "raise KeyboardInterrupt",
    "down_fails": "Path(os.environ['FLEXT_TEARDOWN_COMPOSE']).unlink()",
}


class TestsFlextTestsDockerSessionTeardown:
    """The plugin removes the project its session created, however it ends."""

    @u.Tests.fixture
    @staticmethod
    def sandbox(
        pytester: t.Tests.Pytester, docker_host: str
    ) -> Generator[t.Tests.Pytester]:
        """Provide ``pytester`` with the real daemon named by ``DOCKER_HOST``.

        Yields:
            The sandbox, for the test's whole duration.

        """
        with u.Tests.env_vars_context({c.Tests.DOCKER_HOST_VARIABLE: docker_host}):
            yield pytester

    @staticmethod
    def _run(
        pytester: t.Tests.Pytester, ending: str
    ) -> tuple[t.Tests.RunResult, FlextTestsDocker, str]:
        name = f"flext-teardown-{uuid4().hex[:12]}"
        compose_file = pytester.path / "docker-compose.yml"
        _ = compose_file.write_text(
            "services:\n  web:\n    image: nginx:alpine\n"
            f"    container_name: {name}\n    stop_grace_period: 1s\n",
            encoding="utf-8",
        )
        state_dir = pytester.path / "state"
        pytester.makepyprojecttoml(
            '[tool.pytest.ini_options]\nmarkers = ["docker: needs the daemon"]\n'
        )
        pytester.makeconftest(_CONFTEST)
        pytester.makepyfile(
            test_inner=(
                "import os\nfrom pathlib import Path\nimport pytest\n"
                "@pytest.mark.docker\n"
                f"def test_inner(web):\n    {_ENDINGS[ending]}\n"
            ),
        )
        docker = FlextTestsDocker.compose(
            compose_file,
            target=m.Tests.ContainerConfig(container_name=name, service="web"),
            repository_root=pytester.path,
            state_dir=state_dir,
        )
        with u.Tests.env_vars_context({
            "FLEXT_TEARDOWN_COMPOSE": str(compose_file),
            "FLEXT_TEARDOWN_NAME": name,
            "FLEXT_TEARDOWN_STATE": str(state_dir),
        }):
            result = u.Tests.pytest_subprocess(
                pytester,
                "-p",
                "no:flext_tests_enforcement",
                "-p",
                "no:cacheprovider",
                "-p",
                "no:xdist",
                "test_inner.py",
            )
        return result, docker, name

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
        [("passed", 0), ("failed", 1), ("interrupted", 2)],
    )
    def test_session_end_removes_the_created_project(
        sandbox: t.Tests.Pytester, ending: str, exit_code: int
    ) -> None:
        """Pass, failure and interrupt all leave no container behind."""
        result, docker, name = TestsFlextTestsDockerSessionTeardown._run(
            sandbox, ending
        )
        try:
            tm.that(result.ret, eq=exit_code)
            tm.that(TestsFlextTestsDockerSessionTeardown._gone(docker, name), eq=True)
        finally:
            if not TestsFlextTestsDockerSessionTeardown._gone(docker, name):
                _ = docker.down()

    @staticmethod
    @c.Tests.MARK.slow
    @c.Tests.MARK.docker
    def test_failed_removal_warns_and_keeps_the_session_green(
        sandbox: t.Tests.Pytester,
    ) -> None:
        """A failing ``down()`` prints the warning line and the run exits 0."""
        result, docker, name = TestsFlextTestsDockerSessionTeardown._run(
            sandbox, "down_fails"
        )
        try:
            tm.that(result.ret, eq=0)
            result.stdout.fnmatch_lines([
                f"flext-tests: could not remove compose project {name}: *"
            ])
            tm.that(TestsFlextTestsDockerSessionTeardown._gone(docker, name), eq=False)
        finally:
            _ = (sandbox.path / "docker-compose.yml").write_text(
                "services:\n  web:\n    image: nginx:alpine\n"
                f"    container_name: {name}\n    stop_grace_period: 1s\n",
                encoding="utf-8",
            )
            _ = docker.down()
