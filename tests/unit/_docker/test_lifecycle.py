"""Private docker lifecycle rule test mixins (no Docker daemon involved).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import stat
from collections.abc import Mapping, MutableMapping
from typing import TYPE_CHECKING

import flext_infra

import tests
from tests import c

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from tests import p


class TestsFlextTestsDockerLifecycle:
    """Pure lifecycle rules: decision table, verification, projections."""

    @staticmethod
    def _info(
        status: c.Tests.ContainerStatus,
        health: c.Tests.ContainerHealth,
        container_id: str = "sealed-id",
    ) -> p.Tests.ContainerInfo:
        return tests.m.Tests.ContainerInfo(
            name="lifecycle-rule",
            status=status,
            ports={},
            image="fixture:latest",
            container_id=container_id,
            health=health,
        )

    @staticmethod
    def test_generated_secrets_cover_declared_keys_and_are_writable() -> None:
        """Each declared key gets its own fresh value an env file can carry."""
        for name in c.Tests.SHARED_CONTAINERS:
            keys = tests.FlextTestsDocker.shared_target_config(name).secret_keys
            first = tests.u.Tests.generate_creation_secrets(keys)
            second = tests.u.Tests.generate_creation_secrets(keys)
            tests.tm.that(tuple(first), eq=keys)
            tests.tm.ok(tests.u.Tests.validate_creation_environment(first))
            values = {secret.get_secret_value() for secret in first.values()}
            tests.tm.that(len(values), eq=len(keys))
            tests.tm.that(
                values.isdisjoint(
                    secret.get_secret_value() for secret in second.values()
                ),
                truth=True,
            )

    @staticmethod
    def test_caller_cannot_supply_a_generated_secret() -> None:
        """An owned secret key from the caller fails before any effect."""
        for name in c.Tests.SHARED_CONTAINERS:
            keys = tests.FlextTestsDocker.shared_target_config(name).secret_keys
            if not keys:
                continue
            supplied = {keys[0]: tests.t.SecretStr("caller-value")}
            result = tests.FlextTestsDocker.shared(name).execute(
                creation_environment=supplied,
            )
            tests.tm.fail(result, has=keys[0])

    def test_host_port_is_read_from_published_bindings(self) -> None:
        """A published TCP port resolves; an unpublished one fails typed."""
        info = self._info(
            c.Tests.ContainerStatus.RUNNING,
            c.Tests.ContainerHealth.HEALTHY,
        ).model_copy(update={"ports": {"80/tcp": "49153"}})
        tests.tm.that(tests.tm.ok(tests.u.Tests.resolve_host_port(info, 80)), eq=49153)
        tests.tm.fail(
            tests.u.Tests.resolve_host_port(info, 443),
            code=c.Tests.DockerErrorCode.PORT_NOT_PUBLISHED,
        )

    @staticmethod
    def _inspect(
        health: Mapping[str, str] | None,
        env: Sequence[str] | None,
    ) -> p.Tests.ContainerInspect:
        state: MutableMapping[str, str | Mapping[str, str]] = {"Status": "running"}
        if health is not None:
            state["Health"] = health
        return tests.m.Tests.ContainerInspect.model_validate({
            "Id": "0123456789ab",
            "Image": "sha256:feedface",
            "Name": "/lifecycle-rule",
            "State": state,
            "Config": {"Image": "nginx:alpine", "Env": env, "Labels": {}},
            "NetworkSettings": {
                "Ports": {
                    "80/tcp": [{"HostIp": "127.0.0.1", "HostPort": "49153"}],
                    "443/tcp": None,
                },
            },
        })

    def test_inspect_projects_onto_container_info(self) -> None:
        """Inspect data becomes the typed view: ids, image, published ports."""
        info = tests.u.Tests.container_info(
            "lifecycle-rule",
            self._inspect({"Status": "healthy"}, None),
        )
        tests.tm.that(info.container_id, eq="0123456789ab")
        tests.tm.that(info.image, eq="nginx:alpine")
        tests.tm.that(info.image_id, eq="sha256:feedface")
        tests.tm.that(info.status, eq=c.Tests.ContainerStatus.RUNNING)
        tests.tm.that(info.health, eq=c.Tests.ContainerHealth.HEALTHY)
        tests.tm.that(dict(info.ports), eq={"80/tcp": "49153"})

    def test_inspect_without_healthcheck_is_unknown_health(self) -> None:
        """No Health block, or Docker's 'none', both read as UNKNOWN."""
        for health in (None, {"Status": "none"}):
            info = tests.u.Tests.container_info(
                "lifecycle-rule", self._inspect(health, None)
            )
            tests.tm.that(info.health, eq=c.Tests.ContainerHealth.UNKNOWN)

    def test_container_environment_returns_secrets_and_names_missing_keys(self) -> None:
        """Values come back as secrets; a missing key is named, never a value."""
        inspect = self._inspect(None, ["PLAIN=1", "WITH_EQ=a=b", "BARE"])
        environment = tests.tm.ok(
            tests.u.Tests.container_environment(
                "lifecycle-rule",
                inspect,
                ["PLAIN", "WITH_EQ"],
            ),
        )
        tests.tm.that(
            environment["PLAIN"].get_secret_value(), eq=c.ParserBooleanToken.ONE
        )
        tests.tm.that(environment["WITH_EQ"].get_secret_value(), eq="a=b")
        tests.tm.that(str(environment["PLAIN"]), lacks=c.ParserBooleanToken.ONE)
        missing = tests.u.Tests.container_environment(
            "lifecycle-rule",
            inspect,
            ["PLAIN", "ABSENT", "BARE"],
        )
        tests.tm.fail(
            missing,
            code=c.Tests.DockerErrorCode.ENVIRONMENT_MISSING,
            has=["ABSENT", "BARE"],
            lacks="PLAIN",
        )

    @staticmethod
    def test_creation_env_file_is_private_and_removed(tmp_path: Path) -> None:
        """Creation values live in a 0600 file only inside the block."""
        environment = {"FLEXT_TESTS_SECRET": tests.t.SecretStr("s3cr=t value")}
        with tests.u.Tests.creation_env_file(
            tmp_path, "env-owner", environment
        ) as env_files:
            (env_file,) = env_files
            tests.tm.that(stat.S_IMODE(env_file.stat().st_mode), eq=0o600)
            tests.tm.that(
                env_file.read_text(encoding="utf-8"),
                eq="FLEXT_TESTS_SECRET='s3cr=t value'\n",
            )
        tests.tm.fail(env_file.exists())
        with tests.u.Tests.creation_env_file(tmp_path, "env-owner", {}) as no_files:
            tests.tm.that(no_files, eq=())

    @staticmethod
    def test_creation_env_file_never_overwrites_a_leftover(
        tmp_path: Path,
    ) -> None:
        """A file left by an interrupted run fails instead of being replaced."""
        leftover = tmp_path / f"env-owner{c.Tests.DOCKER_ENV_FILE_SUFFIX}"
        _ = leftover.write_text("LEFT=over\n", encoding="utf-8")
        environment = {"FLEXT_TESTS_SECRET": tests.t.SecretStr("value")}
        with (
            flext_infra.FlextInfraTestRunner.nodes.raises(FileExistsError),
            tests.u.Tests.creation_env_file(tmp_path, "env-owner", environment),
        ):
            tests.tm.ok(leftover.exists())
        tests.tm.that(leftover.read_text(encoding="utf-8"), eq="LEFT=over\n")

    @staticmethod
    def test_unrepresentable_creation_value_is_rejected() -> None:
        """A quote or line break cannot be written literally and is refused."""
        for value in ("it's", "two\nlines"):
            tests.tm.fail(
                tests.u.Tests.validate_creation_environment({
                    "KEY": tests.t.SecretStr(value)
                }),
                has="KEY",
            )
        tests.tm.ok(
            tests.u.Tests.validate_creation_environment({
                "KEY": tests.t.SecretStr("fine")
            })
        )
