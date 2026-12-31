"""Scratch-storage class plugin for flext_tests (T6).

Storage law: tool data lives once at each tool's default location and is
reused. Hypothesis and pytest-benchmark keep their own defaults; the shared
scratch root holds only content-keyed fixture storage. The temporary files of
a run are the opposite: one directory under the settings-owned runtime
directory, which the host keeps in memory, removed when the run ends.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import contextlib
import shutil
import tempfile
from pathlib import Path

import pytest

from flext_tests import FlextTestsSettings, c, t
from flext_tests._utilities import (
    FlextTestsUtilitiesScratchStorage,
    FlextTestsUtilitiesTestContext,
)


class FlextTestsScratchStoragePlugin:
    """Native hooks that own the shared and the temporary storage of a run."""

    @staticmethod
    def _scratch_root(config: t.Tests.Config) -> Path:
        """Return the persistent storage that every worker, run and checkout share.

        Returns:
            Path: The resolved shared scratch root.

        """
        return FlextTestsUtilitiesScratchStorage.scratch_root(
            override=config.getini(c.Tests.SCRATCH_ROOT_INI) or None,
        )

    @staticmethod
    def _open_run(run: contextlib.ExitStack[bool | None]) -> Path:
        """Create the directory of one run and hold its lock until it is removed.

        A killed run cannot remove its directory, so each start removes the
        ones whose lock no process holds any more.

        Returns:
            Path: The private directory, below the settings-owned runtime one.

        """
        lock = FlextTestsUtilitiesTestContext.FileLock
        owner = c.Tests.RUN_OWNER_LOCK
        runtime = FlextTestsSettings.resolve_runtime_dir()
        with lock(runtime / c.Tests.RUNS_LOCK):
            for abandoned in tuple(runtime.glob(f"*/{owner}")):
                with (
                    contextlib.suppress(TimeoutError),
                    lock(abandoned, timeout_seconds=0),
                ):
                    shutil.rmtree(abandoned.parent)
            directory = Path(tempfile.mkdtemp(prefix="pytest-", dir=runtime))
            run.enter_context(lock(directory / owner))
        run.callback(shutil.rmtree, directory)
        return directory

    @staticmethod
    def pytest_configure(config: t.Tests.Config) -> None:
        """Give the run its own temporary directory, removed when the run ends.

        The shared storage derives from the host's temporary directory, so it
        is declared to the process and its children before that one changes. An
        xdist worker inherits everything from its controller. A caller that
        names ``--basetemp`` keeps that directory, and its content, as its own.
        """
        if hasattr(config, "workerinput"):
            return
        shared_root = FlextTestsSettings.fetch_global().shared_root
        run = contextlib.ExitStack()
        config.add_cleanup(run.close)
        directory = str(FlextTestsScratchStoragePlugin._open_run(run))
        environment = run.enter_context(pytest.MonkeyPatch.context())
        environment.setenv(c.Tests.SHARED_ROOT_VARIABLE, str(shared_root))
        environment.setenv("TMPDIR", directory)
        environment.setattr(tempfile, "tempdir", directory)
        config.option.basetemp = config.option.basetemp or f"{directory}/basetemp"

    @pytest.fixture(scope="session")
    @staticmethod
    def scratch_root(request: t.Tests.FixtureRequest) -> Path:
        """Provide the persistent scratch root shared by every worker and run.

        Returns:
            Path: The resolved shared scratch root.

        """
        return FlextTestsScratchStoragePlugin._scratch_root(request.config)

    @staticmethod
    def pytest_addoption(parser: pytest.Parser) -> None:
        """Declare the scratch-root override (the settings own its default)."""
        parser.addini(
            c.Tests.SCRATCH_ROOT_INI,
            default="",
            help="Override the shared scratch root of content-keyed fixture storage.",
        )


__all__: list[str] = ["FlextTestsScratchStoragePlugin"]
