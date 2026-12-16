"""Docker container control facade for FLEXT test infrastructure.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import socket
import time
from collections.abc import Generator, Mapping
from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, override

import flext_tests
from flext_tests import m, p, s, t, u
from flext_tests._docker import FlextTestsDockerSurface

if TYPE_CHECKING:
    from collections.abc import Sequence
    from typing import Self


class FlextTestsDocker(FlextTestsDockerSurface, s[p.Tests.ContainerInfo]):
    """Prepare explicitly selected services without replacing existing data.

    Native Compose and live inspection own runtime identity. The host directory
    holds only leases and private creation artifacts; no cache authorizes reset.
    """

    repository_root: Annotated[
        Path,
        m.Field(description="Workspace root used to resolve compose files."),
    ] = m.Field(default_factory=Path.cwd)

    state_dir: Annotated[
        Path,
        m.Field(
            description="Host directory for leases and private creation artifacts."
        ),
    ] = m.Field(default_factory=u.Tests.docker_state_dir)

    docker_client: Annotated[
        t.Port[t.Tests.DockerSdkClient] | None,
        m.Field(exclude=True, description="Cached Docker SDK client instance."),
    ] = None

    target_config: Annotated[
        m.Tests.ContainerConfig | None,
        m.Field(description="Configured Docker target used by the public DSL."),
    ] = None

    @staticmethod
    def canonical_target_config(
        target: p.Tests.ContainerConfig | None,
    ) -> m.Tests.ContainerConfig | None:
        """Parse the accepted interface into the canonical model exactly once.

        Returns:
            The canonical target configuration, or ``None``.

        """
        if target is None:
            return None
        return m.Tests.ContainerConfig.model_validate(target)

    @staticmethod
    def shared_target_config(
        container_name: str,
    ) -> p.Tests.ContainerConfig:
        """Resolve one shared-container entry into the canonical target config.

        Its compose file resolves from the packaged shared assets, never from
        the caller's checkout.

        Returns:
            The resulting ``m.Tests.ContainerConfig``.

        Raises:
            ValueError: If Unknown shared container; or if Shared container.

        """
        settings = flext_tests.c.Tests.SHARED_CONTAINERS.get(container_name)
        if settings is None:
            msg = f"Unknown shared container: {container_name}"
            raise ValueError(msg)
        compose_file_raw = settings.get("compose_file")
        if not compose_file_raw:
            msg = f"Shared container '{container_name}' missing compose_file"
            raise ValueError(msg)
        target = m.Tests.ContainerConfig.model_validate({
            **settings,
            "compose_file": Path(str(compose_file_raw)),
        })
        compose_path = u.Tests.docker_shared_assets_dir() / str(compose_file_raw)
        return target.model_copy(
            update={"container_name": container_name, "compose_file": compose_path},
        )

    @property
    def client(self) -> p.Result[t.Tests.DockerSdkClient]:
        """Docker client connected on first use through ``u.Tests.docker_sdk_client``.

        Returns:
            The connected client, or the daemon failure with its cause.

        """
        if self.docker_client is None:
            connected = u.Tests.docker_sdk_client(self.repository_root)
            if connected.failure:
                return connected
            self.docker_client = connected.value
        return flext_tests.r[t.Tests.DockerSdkClient].ok(self.docker_client)

    @override
    def _compose_path(self, compose_file: str) -> Path:
        """Resolve a compose path against the configured workspace root.

        Returns:
            The resulting ``Path``.

        """
        compose_path = Path(compose_file)
        return (
            compose_path
            if compose_path.is_absolute()
            else self.repository_root / compose_file
        )

    @override
    def _compose_down(self, compose_path: Path, project: str) -> p.Result[str]:
        """Remove one compose project with its volumes.

        Returns:
            The resulting ``p.Result[str]``.

        """
        if not compose_path.is_file():
            return flext_tests.r[str].fail(
                f"Compose file does not exist: {compose_path}",
                error_code=flext_tests.c.ErrorCode.NOT_FOUND,
            )
        client = u.Tests.docker_compose_client(
            compose_path, project, root=self.repository_root
        )
        if client.failure:
            return flext_tests.r[str].from_failure(client)
        try:
            client.value.compose.down(volumes=True, remove_orphans=True)
        except flext_tests.c.Tests.DOCKER_COMPOSE_ERRORS as exc:
            return flext_tests.r[str].fail_op("Compose down", exc)
        return flext_tests.r[str].ok("Compose down successful")

    def _compose_up(
        self,
        compose_path: Path,
        project: str,
        service: str | None,
    ) -> p.Result[str]:
        """Start one compose project and wait for its health.

        Returns:
            The resulting ``p.Result[str]``.

        """
        client = u.Tests.docker_compose_client(
            compose_path, project, root=self.repository_root
        )
        if client.failure:
            return flext_tests.r[str].from_failure(client)
        try:
            # An EMPTY service list is a python-on-whales no-op; None is every
            # service. `wait` returns only once started services are healthy
            # (or running without a healthcheck); `quiet` keeps compose output
            # in the raised exception.
            client.value.compose.up(
                services=[service] if service else None,
                detach=True,
                recreate=False,
                wait=True,
                quiet=True,
            )
        except flext_tests.c.Tests.DOCKER_COMPOSE_ERRORS as exc:
            self.logger.exception("Compose up failed")
            return flext_tests.r[str].fail_op("Compose up", exc)
        return flext_tests.r[str].ok("Compose up successful")

    @override
    def _inspect(self, container_name: str) -> p.Result[p.Tests.ContainerInspect]:
        """Inspect one container; an absent one fails NOT_PROVISIONED.

        Returns:
            The resulting ``p.Result[p.Tests.ContainerInspect]``.

        """
        client = self.client
        if client.failure:
            return flext_tests.r[p.Tests.ContainerInspect].from_failure(client)
        return u.Tests.docker_inspect(client.value, container_name)

    @staticmethod
    def wait_for_port_ready(
        host: str,
        port: int,
        max_wait: float | None = None,
    ) -> p.Result[bool]:
        """Poll until a TCP port accepts connections or the bound passes.

        The bound is wall-clock, so connection attempts count against it.
        Without ``max_wait`` the ``DOCKER_PROBE_MAX_WAIT_SECONDS`` budget applies.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        probe_budget = (
            max_wait
            if max_wait is not None
            else flext_tests.c.Tests.DOCKER_PROBE_MAX_WAIT_SECONDS
        )
        deadline = time.monotonic() + probe_budget
        while True:
            try:
                with socket.create_connection(
                    (host, port),
                    timeout=flext_tests.c.Tests.DOCKER_TCP_CONNECT_TIMEOUT_SECONDS,
                ):
                    return flext_tests.r[bool].ok(value=True)
            except OSError as exc:
                if time.monotonic() >= deadline:
                    return flext_tests.r[bool].fail(
                        f"TCP {host}:{port} not ready within {probe_budget}s: {exc}",
                        exception=exc,
                    )
            time.sleep(flext_tests.c.Tests.DOCKER_HEALTH_POLL_SECONDS)

    @classmethod
    def shared(
        cls,
        container_name: str,
        *,
        repository_root: Path | None = None,
        state_dir: Path | None = None,
    ) -> Self:
        """Build a DSL-configured service from a shared container constant.

        Returns:
            The resulting ``Self``.

        """
        return cls(
            repository_root=repository_root or Path.cwd(),
            state_dir=state_dir or u.Tests.docker_state_dir(),
            target_config=cls.canonical_target_config(
                cls.shared_target_config(container_name)
            ),
        )

    @classmethod
    def compose(
        cls,
        compose_file: str | Path,
        *,
        target: p.Tests.ContainerConfig | None = None,
        repository_root: Path | None = None,
        state_dir: Path | None = None,
    ) -> Self:
        """Build a DSL-configured service for an explicit compose target.

        Returns:
            The resulting ``Self``.

        """
        resolved_root = repository_root or Path.cwd()
        compose_path = Path(compose_file)
        if not compose_path.is_absolute():
            compose_path = resolved_root / compose_path
        base_target = target or m.Tests.ContainerConfig()
        return cls(
            repository_root=resolved_root,
            state_dir=state_dir or u.Tests.docker_state_dir(),
            target_config=cls.canonical_target_config(
                base_target.model_copy(update={"compose_file": compose_path})
            ),
        )

    @classmethod
    def stack(
        cls,
        compose_file: str | Path,
        *,
        target: p.Tests.ContainerConfig | None = None,
        repository_root: Path | None = None,
        state_dir: Path | None = None,
    ) -> Self:
        """Build a DSL-configured service for a compose stack target.

        Returns:
            The resulting ``Self``.

        """
        return cls.compose(
            compose_file,
            target=target,
            repository_root=repository_root,
            state_dir=state_dir,
        )

    def _compose(self, *, up: bool) -> p.Result[str]:
        """Run the configured compose target in the requested direction.

        Returns:
            The resulting ``p.Result[str]``.

        """
        target = self.target_config
        if target is None:
            return flext_tests.r[str].fail(
                flext_tests.c.Tests.ERR_DOCKER_TARGET_MISSING
            )
        if target.compose_file is None:
            return flext_tests.r[str].fail(
                "Docker target has no compose file configured."
            )
        project = target.project_name or u.Tests.docker_compose_project(
            target.compose_file
        )
        if up:
            return self._compose_up(
                target.compose_file,
                project,
                target.service or None,
            )
        return self._compose_down(target.compose_file, project)

    def up(self) -> p.Result[str]:
        """Start the configured compose target using the DSL state.

        Returns:
            The resulting ``p.Result[str]``.

        """
        return self._compose(up=True)

    def down(self) -> p.Result[str]:
        """Stop the configured compose target using the DSL state.

        Returns:
            The resulting ``p.Result[str]``.

        """
        return self._compose(up=False)

    def ready(
        self,
        *,
        port: int | None = None,
        max_wait: int | None = None,
    ) -> p.Result[bool]:
        """Probe the configured host and port, as given, until it accepts TCP.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        target = self.target_config
        if target is None:
            return flext_tests.r[bool].fail(
                flext_tests.c.Tests.ERR_DOCKER_TARGET_MISSING
            )
        resolved_port = target.port if port is None else port
        if resolved_port is None:
            return flext_tests.r[bool].fail(
                f"Docker target {target.container_name} has no configured "
                f"readiness port.",
            )
        return self.wait_for_port_ready(
            target.host,
            resolved_port,
            max_wait=target.startup_timeout if max_wait is None else max_wait,
        )

    def _target_error(self) -> str | None:
        """Explain why the configured target cannot run the lifecycle.

        Returns:
            The resulting ``str | None``.

        """
        target = self.target_config
        if target is None:
            return flext_tests.c.Tests.ERR_DOCKER_TARGET_MISSING
        if not target.container_name or target.compose_file is None:
            return flext_tests.c.Tests.ERR_DOCKER_TARGET_NOT_INSPECTABLE
        if not target.service:
            return "Docker target has no selected Compose service"
        return None

    def _validated_container(
        self,
    ) -> p.Result[tuple[p.Tests.ContainerConfig, str]]:
        """Return the configured target and its name when it can be inspected.

        Returns:
            The validated target and name, or the declared failure.

        """
        target = self.target_config
        error = self._target_error()
        if target is None or target.container_name is None or error is not None:
            return flext_tests.r[tuple[p.Tests.ContainerConfig, str]].fail(error)
        return flext_tests.r[tuple[p.Tests.ContainerConfig, str]].ok((
            target,
            target.container_name,
        ))

    @contextmanager
    def session(self) -> Generator[p.Tests.ContainerInfo]:
        """Claim a selected service until the session's last use.

        The claim is separate from the mutation lease: concurrent workers
        must still be able to inspect and prepare an already claimed target.

        Yields:
            The inspected service after health and port readiness checks.

        """
        target, name = self._validated_container().unwrap()
        endpoint = u.Tests.docker_endpoint(self.repository_root).unwrap()
        if not endpoint.startswith("unix://"):
            # Host file locks cannot elect a last user of a remote daemon.
            yield self.execute().unwrap()
            return
        claim = u.Tests.docker_session_lock_file(self.state_dir, name)
        nonce = flext_tests.c.Tests.DOCKER_SESSION_NONCE
        with (
            ExitStack() as stack,
            u.Tests.FileLock(
                claim, shared=True, timeout_seconds=target.lock_timeout_seconds
            ),
        ):
            with self.lease():
                existing = self.fetch_container_info(name)
            if (
                existing.success
                and existing.value.status == flext_tests.c.Tests.ContainerStatus.RUNNING
            ):
                info = self.verify().unwrap()
            else:
                info = self.execute(
                    creation_environment=u.Tests.generate_creation_secrets((nonce,))
                ).unwrap()
            stack.callback(self._release_session, info)
            yield info

    def _owner_file(self, name: str) -> Path:
        """Return the host path of the non-secret creation receipt."""
        suffix = flext_tests.c.Tests.DOCKER_SESSION_OWNER_SUFFIX
        return self.state_dir / f"{name}{suffix}"

    def _owns_start(self, name: str, inspect: p.Tests.ContainerInspect) -> bool:
        """Match the original creation and most recent session start.

        Returns:
            Whether the receipt still identifies this running instance.

        """
        proof = u.Tests.docker_session_proof(inspect)
        if proof is None:
            return False
        try:
            return self._owner_file(name).read_text(encoding="utf-8") == proof
        except FileNotFoundError:
            return False

    def _release_session(self, info: p.Tests.ContainerInfo) -> None:
        """Stop only this run by ID, preserving credentials and named volumes."""
        name = info.name
        with u.Tests.docker_session_release(self.state_dir, name) as last:
            if not last or not self._owner_file(name).is_file():
                return
            inspected = self._inspect(name)
            if (
                inspected.failure
                and inspected.error_code
                == flext_tests.c.Tests.DockerErrorCode.NOT_PROVISIONED
            ):
                return
            current = inspected.unwrap()
            if (
                current.id == info.container_id
                and current.state.status == flext_tests.c.Tests.ContainerStatus.RUNNING
                and self._owns_start(name, current)
            ):
                _ = u.Tests.docker_stop_session(
                    self.client.unwrap(), current.id
                ).unwrap()

    def _record_start(
        self, name: str, expected_id: str, nonce: t.SecretStr | None = None
    ) -> p.Result[p.Tests.ContainerInfo]:
        """Require matching live creation evidence before recording authority.

        Returns:
            The authenticated service or a failure without environment values.

        """
        inspected = self._inspect(name)
        if inspected.failure:
            return flext_tests.r[p.Tests.ContainerInfo].from_failure(inspected)
        current = inspected.value
        proof = u.Tests.docker_session_proof(current)
        key = flext_tests.c.Tests.DOCKER_SESSION_NONCE
        if (
            current.id != expected_id
            or not proof
            or (
                nonce is not None
                and f"{key}={nonce.get_secret_value()}"
                not in (current.config.env or ())
            )
        ):
            return flext_tests.r[p.Tests.ContainerInfo].fail(
                f"Cannot authenticate Docker session creation for {name}"
            )
        return u.Cli.atomic_write_text_file(self._owner_file(name), proof).map(
            lambda _: u.Tests.container_info(name, current)
        )

    @contextmanager
    def lease(self) -> Generator[None]:
        """Hold the shared session lease of the configured container.

        Sessions that use a container hold its lease; a recreation waits for
        every lease to be released, up to the target's lock timeout. An
        ``execute`` that must mutate cannot run inside its own session's
        lease: ensure first, then lease.

        Raises:
            ValueError: If ``target is None or target.container_name is None or error is
                not None``.

        """
        target = self.target_config
        error = self._target_error()
        if target is None or target.container_name is None or error is not None:
            raise ValueError(error)
        with u.Tests.FileLock(
            u.Tests.docker_lease_lock_file(self.state_dir, target.container_name),
            shared=True,
            timeout_seconds=target.lock_timeout_seconds,
        ):
            yield

    @override
    def execute(
        self,
        *,
        initializer: p.Tests.ContainerInitializer | None = None,
        readiness_probe: p.Tests.ReadinessProbe | None = None,
        creation_environment: Mapping[str, t.SecretStr] | None = None,
    ) -> p.Result[p.Tests.ContainerInfo]:
        """Create a missing selected service and preserve an existing container.

        Creation and start use Compose with --no-recreate under the exclusive
        lease. Drift and unhealthy services fail without resetting their data.
        ``creation_environment`` is used only when the service is absent.

        Returns:
            The resulting ``p.Result[p.Tests.ContainerInfo]``.

        """
        validated = self._validated_container()
        if validated.failure:
            return flext_tests.r[p.Tests.ContainerInfo].fail(validated.error)
        target, container_name = validated.value
        environment = creation_environment or {}
        owned = sorted(set(environment).intersection(target.secret_keys))
        if owned:
            return flext_tests.r[p.Tests.ContainerInfo].fail(
                flext_tests.c.Tests.ERR_DOCKER_GENERATED_KEYS.format(
                    name=target.container_name,
                    keys=", ".join(owned),
                ),
            )
        validated = u.Tests.validate_creation_environment(environment)
        if validated.failure:
            return flext_tests.r[p.Tests.ContainerInfo].from_failure(validated)
        try:
            with u.Tests.FileLock(
                u.Tests.docker_lease_lock_file(self.state_dir, container_name),
                timeout_seconds=target.lock_timeout_seconds,
            ):
                return self._ensure_present(target, initializer, environment).flat_map(
                    lambda info: self._serve(target, info, readiness_probe),
                )
        except TimeoutError as exc:
            return flext_tests.r[p.Tests.ContainerInfo].fail(
                str(exc),
                error_code=flext_tests.c.Tests.DockerErrorCode.LOCK_TIMEOUT,
                exception=exc,
            )

    def _ensure_present(
        self,
        target: p.Tests.ContainerConfig,
        initializer: p.Tests.ContainerInitializer | None,
        environment: Mapping[str, t.SecretStr],
    ) -> p.Result[p.Tests.ContainerInfo]:
        """Create only an absent selected service; preserve an existing identity.

        Returns:
            The inspected container or its original preparation failure.

        """
        name = target.container_name or ""
        fetched = self.fetch_container_info(name)
        if (
            fetched.failure
            and fetched.error_code
            == flext_tests.c.Tests.DockerErrorCode.NOT_PROVISIONED
        ):
            fetched = self._create_selected(target, initializer, environment)
        if fetched.failure:
            return fetched
        checked = self._check_declaration(target, fetched.value)
        if checked.failure:
            return flext_tests.r[p.Tests.ContainerInfo].from_failure(checked)
        if fetched.value.status in {
            flext_tests.c.Tests.ContainerStatus.EXITED,
            flext_tests.c.Tests.ContainerStatus.CREATED,
        }:
            if flext_tests.c.Tests.DOCKER_SESSION_NONCE in environment:
                current = self._inspect(name)
                if current.failure:
                    return flext_tests.r[p.Tests.ContainerInfo].from_failure(current)
                if (
                    current.value.id == fetched.value.container_id
                    and current.value.state.status
                    == flext_tests.c.Tests.ContainerStatus.EXITED
                    and self._owns_start(name, current.value)
                ):
                    return u.Tests.docker_resume_session(
                        self.client.unwrap(), current.value.id
                    ).flat_map(lambda _: self._record_start(name, current.value.id))
            return self._start_existing(target, name)
        return fetched

    def _create_selected(
        self,
        target: p.Tests.ContainerConfig,
        initializer: p.Tests.ContainerInitializer | None,
        environment: Mapping[str, t.SecretStr],
    ) -> p.Result[p.Tests.ContainerInfo]:
        """Prepare the selected absent service with native creation secrets.

        Returns:
            Its inspected identity after the creation-only initializer.

        """
        name = target.container_name or ""
        with u.Tests.creation_env_file(
            self.state_dir,
            name,
            {**environment, **u.Tests.generate_creation_secrets(target.secret_keys)},
        ) as env_files:
            created = u.Tests.docker_compose_up(
                target, env_files, root=self.repository_root
            )
        if created.failure:
            return flext_tests.r[p.Tests.ContainerInfo].from_failure(created)
        fetched = self.fetch_container_info(name)
        nonce = environment.get(flext_tests.c.Tests.DOCKER_SESSION_NONCE)
        if fetched.success and nonce is not None:
            fetched = self._record_start(name, fetched.value.container_id, nonce)
        if fetched.failure or initializer is None:
            return fetched
        return initializer(fetched.value).map(lambda _: fetched.value)

    def _start_existing(
        self,
        target: p.Tests.ContainerConfig,
        container_name: str,
    ) -> p.Result[p.Tests.ContainerInfo]:
        """Start a stopped existing container with the secrets it was created with.

        Compose recreates a container whose declared values differ, so the
        start passes back exactly the values read from the container.

        Returns:
            The resulting ``p.Result[p.Tests.ContainerInfo]``.

        """
        kept = self.fetch_container_environment(container_name, target.secret_keys)
        if kept.failure:
            return flext_tests.r[p.Tests.ContainerInfo].from_failure(kept)
        with u.Tests.creation_env_file(
            self.state_dir,
            container_name,
            kept.value,
        ) as env_files:
            started = u.Tests.docker_compose_up(
                target, env_files, root=self.repository_root
            )
        return started.flat_map(lambda _: self.fetch_container_info(container_name))

    def _check_declaration(
        self,
        target: p.Tests.ContainerConfig,
        info: p.Tests.ContainerInfo,
    ) -> p.Result[bool]:
        """Compare Compose's resolved declaration with the existing runtime.

        Returns:
            Success or the drift facet, without exposing environment values.

        """
        compose_file = target.compose_file
        if compose_file is None:
            return flext_tests.r[bool].fail(
                flext_tests.c.Tests.ERR_DOCKER_TARGET_NOT_INSPECTABLE
            )
        inspected = self._inspect(info.name)
        if inspected.failure:
            return flext_tests.r[bool].from_failure(inspected)
        environment = dict(
            entry.split("=", 1)
            for entry in inspected.value.config.env or ()
            if "=" in entry
        )
        with u.Tests.env_vars_context(environment):
            client = u.Tests.docker_compose_client(
                compose_file,
                target.project_name or u.Tests.docker_compose_project(compose_file),
                root=self.repository_root,
            )
            if client.failure:
                return flext_tests.r[bool].from_failure(client)
            try:
                declared = client.value.compose.config()
            except flext_tests.c.Tests.DOCKER_COMPOSE_ERRORS as exc:
                return flext_tests.r[bool].fail_op("Resolve Compose declaration", exc)
        service = (declared.services or {}).get(target.service)
        if service is None:
            return flext_tests.r[bool].fail(
                f"Compose service is not declared: {target.service}"
            )
        return u.Tests.docker_declaration_matches(service, info, inspected.value)

    def _serve(
        self,
        target: p.Tests.ContainerConfig,
        info: p.Tests.ContainerInfo,
        readiness_probe: p.Tests.ReadinessProbe | None,
    ) -> p.Result[p.Tests.ContainerInfo]:
        """Wait, within startup_timeout, for health, the published port and probe.

        Returns:
            The resulting ``p.Result[p.Tests.ContainerInfo]``.

        """
        deadline = time.monotonic() + target.startup_timeout
        settled = self._await_health(info, deadline, target.startup_timeout)
        if settled.failure:
            return settled
        current = settled.value
        if (
            current.status != flext_tests.c.Tests.ContainerStatus.RUNNING
            or current.health
            not in {
                flext_tests.c.Tests.ContainerHealth.HEALTHY,
                flext_tests.c.Tests.ContainerHealth.UNKNOWN,
            }
        ):
            return flext_tests.r[p.Tests.ContainerInfo].fail(
                flext_tests.c.Tests.ERR_DOCKER_UNHEALTHY.format(
                    name=current.name,
                    status=current.status,
                    health=current.health,
                ),
                error_code=flext_tests.c.Tests.DockerErrorCode.UNHEALTHY,
            )
        if target.port is not None:
            listening = self._await_port(target, current, deadline)
            if listening.failure:
                return flext_tests.r[p.Tests.ContainerInfo].from_failure(listening)
        if readiness_probe is not None:
            probed = self._poll_readiness(
                current,
                readiness_probe,
                deadline,
                target.startup_timeout,
            )
            if probed.failure:
                return flext_tests.r[p.Tests.ContainerInfo].from_failure(probed)
        return flext_tests.r[p.Tests.ContainerInfo].ok(current)

    def _await_port(
        self,
        target: p.Tests.ContainerConfig,
        info: p.Tests.ContainerInfo,
        deadline: float,
    ) -> p.Result[bool]:
        """Wait for the published host port of the target's container port.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        host_port = u.Tests.resolve_host_port(info, target.port or 0)
        if host_port.failure:
            return flext_tests.r[bool].from_failure(host_port)
        listening = self.wait_for_port_ready(
            target.host,
            host_port.value,
            max_wait=deadline - time.monotonic(),
        )
        if listening.failure:
            return flext_tests.r[bool].fail(
                flext_tests.c.Tests.ERR_DOCKER_READINESS_TIMEOUT.format(
                    name=info.name,
                    timeout=target.startup_timeout,
                    detail=listening.error,
                ),
                error_code=flext_tests.c.Tests.DockerErrorCode.READINESS_TIMEOUT,
                exception=listening.exception,
            )
        return listening

    def _await_health(
        self,
        info: p.Tests.ContainerInfo,
        deadline: float,
        timeout: int,
    ) -> p.Result[p.Tests.ContainerInfo]:
        """Poll a starting healthcheck until it settles or the deadline passes.

        Returns:
            The resulting ``p.Result[p.Tests.ContainerInfo]``.

        """
        current = info
        while current.health == flext_tests.c.Tests.ContainerHealth.STARTING:
            if time.monotonic() >= deadline:
                return flext_tests.r[p.Tests.ContainerInfo].fail(
                    flext_tests.c.Tests.ERR_DOCKER_READINESS_TIMEOUT.format(
                        name=current.name,
                        timeout=timeout,
                        detail="healthcheck still starting",
                    ),
                    error_code=flext_tests.c.Tests.DockerErrorCode.READINESS_TIMEOUT,
                )
            time.sleep(flext_tests.c.Tests.DOCKER_HEALTH_POLL_SECONDS)
            refreshed = self.fetch_container_info(current.name)
            if refreshed.failure:
                return refreshed
            current = refreshed.value
        return flext_tests.r[p.Tests.ContainerInfo].ok(current)

    @staticmethod
    def _poll_readiness(
        info: p.Tests.ContainerInfo,
        readiness_probe: p.Tests.ReadinessProbe,
        deadline: float,
        timeout: int,
    ) -> p.Result[bool]:
        """Poll a readiness probe until it reports True or the deadline passes.

        Returns:
            The resulting ``p.Result[bool]``.

        """
        while True:
            probed = readiness_probe(info)
            if probed.success and probed.value:
                return flext_tests.r[bool].ok(value=True)
            detail = probed.error if probed.failure else "probe reported not ready"
            if time.monotonic() >= deadline:
                return flext_tests.r[bool].fail(
                    flext_tests.c.Tests.ERR_DOCKER_READINESS_TIMEOUT.format(
                        name=info.name,
                        timeout=timeout,
                        detail=detail,
                    ),
                    error_code=flext_tests.c.Tests.DockerErrorCode.READINESS_TIMEOUT,
                )
            time.sleep(flext_tests.c.Tests.DOCKER_HEALTH_POLL_SECONDS)

    def verify(
        self,
        *,
        readiness_probe: p.Tests.ReadinessProbe | None = None,
        required_environment: Sequence[str] = (),
    ) -> p.Result[p.Tests.ContainerInfo]:
        """Check, without changing anything, that the container is usable.

        Reports native declaration drift, readiness and environment failures.
        Verification never creates, starts or replaces a service.

        Returns:
            The resulting ``p.Result[p.Tests.ContainerInfo]``.

        """
        validated = self._validated_container()
        if validated.failure:
            return flext_tests.r[p.Tests.ContainerInfo].fail(validated.error)
        target, container_name = validated.value
        try:
            with self.lease():
                return self.fetch_container_info(container_name).flat_map(
                    lambda info: (
                        self
                        ._check_declaration(target, info)
                        .flat_map(
                            lambda _: self.fetch_container_environment(
                                info.name, required_environment
                            )
                        )
                        .flat_map(lambda _: self._serve(target, info, readiness_probe))
                    ),
                )
        except TimeoutError as exc:
            return flext_tests.r[p.Tests.ContainerInfo].fail(
                str(exc),
                error_code=flext_tests.c.Tests.DockerErrorCode.LOCK_TIMEOUT,
                exception=exc,
            )


tk: type[FlextTestsDocker] = FlextTestsDocker
"""Docker container control facade alias for flext_tests."""

__all__: list[str] = ["FlextTestsDocker", "tk"]
