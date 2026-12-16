"""Docker SDK and compose client owner of the test container lifecycle.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from docker import DockerClient
from docker.constants import DEFAULT_DOCKER_API_VERSION
from docker.errors import DockerException, NotFound
from docker.utils import kwargs_from_env
from dotenv import dotenv_values
from flext_cli import u
from python_on_whales import DockerClient as ComposeDockerClient

import flext_tests
from flext_tests import _utilities, p, t

if TYPE_CHECKING:
    from python_on_whales.components.compose.models import ComposeConfigService


class FlextTestsUtilitiesDockerClient:
    """One endpoint, chosen before connecting; failures keep their cause."""

    @staticmethod
    def docker_declaration_matches(
        service: ComposeConfigService,
        info: p.Tests.ContainerInfo,
        inspect: p.Tests.ContainerInspect,
    ) -> p.Result[bool]:
        """Validate native declared runtime facts without resetting data.

        Returns:
            Success or the names of mismatched facts, never private values.

        """
        drift: list[str] = []
        if service.container_name and service.container_name != info.name:
            drift.append("container name")
        if service.image and service.image != info.image:
            drift.append("image")
        actual = dict(
            entry.split("=", 1) for entry in inspect.config.env or () if "=" in entry
        )
        if isinstance(service.environment, dict):
            drift.extend(
                f"environment key {key}"
                for key, value in service.environment.items()
                if value is not None and actual.get(key) != str(value)
            )
        drift.extend(
            f"published port {port.target}"
            for port in service.ports or ()
            if port.target is not None
            and port.published is not None
            and port.published > 0
            and info.ports.get(f"{port.target}/{port.protocol or 'tcp'}")
            != str(port.published)
        )
        if drift:
            return flext_tests.r[bool].fail(
                f"Container {info.name} differs from Compose: {', '.join(drift)}"
            )
        return flext_tests.r[bool].ok(value=True)

    @staticmethod
    def docker_endpoint(root: Path) -> p.Result[str]:
        """Resolve the daemon the untracked test-environment file names.

        The project's untracked ``.env`` is the single endpoint owner: the
        applicability probe, every SDK client and the generated isolated
        environment read the ``DOCKER_HOST`` it declares, never the process
        environment or a discovered socket.

        Returns:
            The configured endpoint URL, or the unmet-prerequisite failure.

        """
        env_file = root / flext_tests.c.Tests.DOCKER_LOCAL_ENV_FILE
        configured = (
            dotenv_values(env_file, interpolate=False).get(
                flext_tests.c.Tests.DOCKER_HOST_VARIABLE
            )
            if env_file.is_file()
            else None
        )
        if not configured:
            return flext_tests.r[str].fail(
                flext_tests.c.Tests.DOCKER_NOT_CONFIGURED_REASON
            )
        return flext_tests.r[str].ok(configured)

    @staticmethod
    def docker_environment_file(directory: Path, root: Path) -> p.Result[Path]:
        """Write the isolated test environment of Docker-provisioned tests.

        The file is generated per test, never the developer's untracked
        ``.env``: it declares the configured daemon endpoint so every client
        the test starts talks to the same Docker.

        Returns:
            The written ``.env`` path inside ``directory``, or the
            unmet-prerequisite failure.

        """
        env_file = directory / flext_tests.c.Tests.DOCKER_LOCAL_ENV_FILE
        endpoint = FlextTestsUtilitiesDockerClient.docker_endpoint(root)
        if endpoint.failure:
            return flext_tests.r[Path].from_failure(endpoint)
        _ = env_file.write_text(
            f"{flext_tests.c.Tests.DOCKER_HOST_VARIABLE}{flext_tests.c.Tests.DOCKER_ENV_SEPARATOR}"
            f"{endpoint.value}\n",
            encoding="utf-8",
        )
        env_file.chmod(flext_tests.c.Tests.DOCKER_ENV_FILE_MODE)
        return flext_tests.r[Path].ok(env_file)

    @staticmethod
    def docker_sdk_client(root: Path) -> p.Result[t.Tests.DockerSdkClient]:
        """Connect to the configured endpoint and prove the daemon answers a ping.

        Returns:
            The connected client, or a failure carrying the daemon error.

        """
        endpoint = FlextTestsUtilitiesDockerClient.docker_endpoint(root)
        if endpoint.failure:
            return flext_tests.r[t.Tests.DockerSdkClient].from_failure(endpoint)
        try:
            client = DockerClient(
                base_url=endpoint.value,
                tls=kwargs_from_env().get("tls", False),
                version=DEFAULT_DOCKER_API_VERSION,
            )
        except DockerException as exc:
            return flext_tests.r[t.Tests.DockerSdkClient].fail_op("Connect Docker", exc)
        try:
            _ = client.ping()
        except (DockerException, OSError) as exc:
            client.close()
            return flext_tests.r[t.Tests.DockerSdkClient].fail_op("Ping Docker", exc)
        return flext_tests.r[t.Tests.DockerSdkClient].ok(client)

    @staticmethod
    def docker_inspect(
        client: t.Tests.DockerSdkClient,
        container_name: str,
    ) -> p.Result[p.Tests.ContainerInspect]:
        """Inspect one container; an absent one fails ``NOT_PROVISIONED``.

        Returns:
            The validated inspect payload, or the typed failure.

        """
        try:
            container = client.containers.get(container_name)
        except NotFound as exc:
            return flext_tests.r[p.Tests.ContainerInspect].fail(
                flext_tests.c.Tests.ERR_DOCKER_NOT_PROVISIONED.format(
                    name=container_name
                ),
                error_code=flext_tests.c.Tests.DockerErrorCode.NOT_PROVISIONED,
                exception=exc,
            )
        except (DockerException, OSError) as exc:
            return flext_tests.r[p.Tests.ContainerInspect].fail_op(
                "Inspect container", exc
            )
        return u.try_(
            lambda: flext_tests.m.Tests.ContainerInspect.model_validate(
                container.attrs
            ),
            catch=flext_tests.c.EXC_VALIDATION_VALUE,
            op_name=f"Parse docker inspect of {container_name}",
        )

    @staticmethod
    def docker_stop_session(
        client: t.Tests.DockerSdkClient, identity: str
    ) -> p.Result[bool]:
        """Stop the authenticated container by ID without removing any data.

        Returns:
            Success or the daemon's stop failure.

        """
        try:
            client.api.stop(identity)
        except (DockerException, OSError) as exc:
            return flext_tests.r[bool].fail_op("Stop session container", exc)
        return flext_tests.r[bool].ok(value=True)

    @staticmethod
    def docker_resume_session(
        client: t.Tests.DockerSdkClient, identity: str
    ) -> p.Result[bool]:
        """Resume the same container with its original creation environment.

        Returns:
            Success or the daemon's restart failure.

        """
        try:
            client.api.start(identity)
        except (DockerException, OSError) as exc:
            return flext_tests.r[bool].fail_op("Restart session container", exc)
        return flext_tests.r[bool].ok(value=True)

    @staticmethod
    def docker_compose_client(
        compose_file: Path,
        project: str,
        env_files: tuple[Path, ...] = (),
        *,
        root: Path,
    ) -> p.Result[t.Tests.ComposeClient]:
        """Bind one compose file, its project and its env files to a client.

        Returns:
            The compose client for that project.

        """
        return FlextTestsUtilitiesDockerClient.docker_endpoint(root).map(
            lambda host: ComposeDockerClient(
                client_type="docker",
                host=host,
                compose_files=[compose_file],
                compose_project_name=project,
                compose_env_files=list(env_files),
            )
        )

    @staticmethod
    def docker_compose_up(
        target: p.Tests.ContainerConfig,
        env_files: tuple[Path, ...],
        *,
        root: Path,
    ) -> p.Result[bool]:
        """Run compose up with --wait bounded by the target's startup timeout.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        compose_file = target.compose_file
        if compose_file is None:
            return flext_tests.r[bool].fail(
                flext_tests.c.Tests.ERR_DOCKER_TARGET_NOT_INSPECTABLE
            )
        client = FlextTestsUtilitiesDockerClient.docker_compose_client(
            compose_file,
            target.project_name
            or _utilities.FlextTestsUtilitiesDockerLifecycle.docker_compose_project(
                compose_file,
            ),
            env_files,
            root=root,
        )
        if client.failure:
            return flext_tests.r[bool].from_failure(client)
        try:
            client.value.compose.up(
                services=[target.service] if target.service else None,
                detach=True,
                recreate=False,
                dependencies=False,
                wait=True,
                wait_timeout=target.startup_timeout,
                quiet=True,
            )
        except flext_tests.c.Tests.DOCKER_COMPOSE_ERRORS as exc:
            return flext_tests.r[bool].fail_op("Compose up", exc)
        return flext_tests.r[bool].ok(value=True)


__all__: list[str] = ["FlextTestsUtilitiesDockerClient"]
