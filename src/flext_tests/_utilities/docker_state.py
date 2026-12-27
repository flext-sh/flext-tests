"""Host-scoped leases and private Docker creation artifacts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import hashlib
from collections.abc import Generator
from contextlib import ExitStack, contextmanager
from pathlib import Path

import flext_tests


class FlextTestsUtilitiesDockerState:
    """Resolve the native assets and host service lease paths."""

    @staticmethod
    def docker_session_lock_file(state_dir: Path, name: str) -> Path:
        """Return the session claim path, separate from the mutation lease."""
        return state_dir / f"{name}{flext_tests.c.Tests.DOCKER_SESSION_LOCK_SUFFIX}"

    @staticmethod
    @contextmanager
    def docker_session_release(state_dir: Path, name: str) -> Generator[bool]:
        """Elect the last claimant without waiting for an existing service user.

        Yields:
            Whether this caller holds both exclusive locks.

        """
        with ExitStack() as locks:
            try:
                for path in (
                    FlextTestsUtilitiesDockerState.docker_session_lock_file(
                        state_dir, name
                    ),
                    FlextTestsUtilitiesDockerState.docker_lease_lock_file(
                        state_dir, name
                    ),
                ):
                    locks.enter_context(
                        flext_tests.u.Tests.FileLock(path, timeout_seconds=0)
                    )
            except TimeoutError:
                yield False
            else:
                yield True

    @staticmethod
    def docker_session_proof(
        inspect: flext_tests.p.Tests.ContainerInspect,
    ) -> str | None:
        """Bind the session nonce to one immutable ID and daemon start.

        Returns:
            A digest only when all three facts are unambiguous.

        """
        prefix = f"{flext_tests.c.Tests.DOCKER_SESSION_NONCE}="
        matches = [
            entry.removeprefix(prefix)
            for entry in inspect.config.env or ()
            if entry.startswith(prefix)
        ]
        if (
            len(matches) != 1
            or not matches[0]
            or not inspect.id
            or not inspect.state.started_at
        ):
            return None
        identity = f"{inspect.id}\n{inspect.state.started_at}\n{matches[0]}"
        return hashlib.sha256(identity.encode()).hexdigest()

    @staticmethod
    def host_state_root() -> Path:
        """Return the shared root every checkout of the host shares."""
        return flext_tests.FlextTestsSettings.fetch_global().shared_root.joinpath(
            *flext_tests.c.Tests.HOST_STATE_DIR_PARTS
        )

    @staticmethod
    def docker_state_dir() -> Path:
        """Return the host directory for leases and private creation artifacts."""
        return flext_tests.FlextTestsSettings.fetch_global().shared_root.joinpath(
            *flext_tests.c.Tests.DOCKER_STATE_DIR_PARTS
        )

    @staticmethod
    def docker_shared_assets_dir() -> Path:
        """Return the packaged root the shared-container compose files resolve from."""
        return (
            Path(__file__).resolve().parents[1]
            / flext_tests.c.Tests.DOCKER_SHARED_ASSETS_DIR
        )

    @staticmethod
    def docker_lease_lock_file(state_dir: Path, container_name: str) -> Path:
        """Return the lock shared by the sessions that use one container."""
        return (
            state_dir
            / f"{container_name}{flext_tests.c.Tests.DOCKER_LEASE_LOCK_SUFFIX}"
        )


__all__: list[str] = ["FlextTestsUtilitiesDockerState"]
