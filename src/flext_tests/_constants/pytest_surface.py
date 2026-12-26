"""pytest constants the test tier reads through ``c.Tests``.

flext-tests is the pytest plugin, so pytest is a layer-zero library of its
facade families (ADR-028, operator ruling 2026-10-24); a test module never
imports pytest and reads these members instead. flext-tests is their single
owner: flext-infra owns its own exit-code surface without importing pytest.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import ClassVar

import pytest


class FlextTestsConstantsPytest:
    """pytest constants, enums and exceptions published under ``c.Tests``."""

    MARK: ClassVar[pytest.MarkGenerator] = pytest.mark
    ExitCode = pytest.ExitCode
    FixtureLookupError = pytest.FixtureLookupError
    UsageError = pytest.UsageError


__all__: list[str] = ["FlextTestsConstantsPytest"]
