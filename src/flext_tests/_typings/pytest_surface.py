"""pytest public types the test tier reads through ``t.Tests``.

flext-tests is the pytest plugin, so pytest is a layer-zero library of its
facade families (ADR-028, operator ruling 2026-10-24); a test module never
imports pytest and reads these members instead. flext-tests is their single
owner: no production library loads this holder (FLEXT ADR-018).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import pytest


class FlextTestsTypesPytest:
    """pytest types published under ``t.Tests``."""

    type CaptureFixture[AnyStrT: (str, bytes)] = pytest.CaptureFixture[AnyStrT]
    type Collector = pytest.Collector
    type Config = pytest.Config
    type ExceptionInfo[E: BaseException] = pytest.ExceptionInfo[E]
    type FixtureRequest = pytest.FixtureRequest
    type Item = pytest.Item
    type LogCaptureFixture = pytest.LogCaptureFixture
    type MarkDecorator = pytest.MarkDecorator
    type Metafunc = pytest.Metafunc
    type MonkeyPatch = pytest.MonkeyPatch
    type Parser = pytest.Parser
    type PytestPluginManager = pytest.PytestPluginManager
    type Pytester = pytest.Pytester
    type RunResult = pytest.RunResult
    type Session = pytest.Session
    type StashKey[V] = pytest.StashKey[V]
    type TempPathFactory = pytest.TempPathFactory
    type TestReport = pytest.TestReport
    # What xdist hands ``pytest_testnodedown``: None (clean finish), a str (lost
    # connection or keyboard interrupt), the execnet remote error or the captured
    # ``ExceptionInfo`` of a crash (xdist workermanage.py and dsession.py).
    type WorkerDownError = (
        str | BaseException | pytest.ExceptionInfo[BaseException] | None
    )


__all__: list[str] = ["FlextTestsTypesPytest"]
