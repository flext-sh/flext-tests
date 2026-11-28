# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Tests. Utilities package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_tests._utilities.base import FlextTestsUtilitiesBase
    from flext_tests._utilities.container import FlextTestsUtilitiesContainerHelpers
    from flext_tests._utilities.docker_client import FlextTestsUtilitiesDockerClient
    from flext_tests._utilities.docker_lifecycle import (
        FlextTestsUtilitiesDockerLifecycle,
    )
    from flext_tests._utilities.docker_state import FlextTestsUtilitiesDockerState
    from flext_tests._utilities.enforcement import FlextTestsUtilitiesEnforcement
    from flext_tests._utilities.environment import FlextTestsUtilitiesEnvironment
    from flext_tests._utilities.files import FlextTestsUtilitiesFiles
    from flext_tests._utilities.fixtures_dsl import FlextTestsUtilitiesFixturesDSL
    from flext_tests._utilities.governance import FlextTestsUtilitiesFlextGovernance
    from flext_tests._utilities.handler import FlextTestsUtilitiesFlextHandler
    from flext_tests._utilities.http import FlextTestsUtilitiesHttp
    from flext_tests._utilities.matchers import FlextTestsUtilitiesMatchers
    from flext_tests._utilities.namespace import FlextTestsUtilitiesNamespace
    from flext_tests._utilities.payload import FlextTestsUtilitiesPayload
    from flext_tests._utilities.pytest_surface import FlextTestsUtilitiesPytest
    from flext_tests._utilities.result import FlextTestsUtilitiesResult
    from flext_tests._utilities.scratch_storage import FlextTestsUtilitiesScratchStorage
    from flext_tests._utilities.settings import FlextTestsUtilitiesConfigHelpers
    from flext_tests._utilities.testcontext import FlextTestsUtilitiesTestContext


__all__: tuple[str, ...] = (
    "FlextTestsUtilitiesBase",
    "FlextTestsUtilitiesConfigHelpers",
    "FlextTestsUtilitiesContainerHelpers",
    "FlextTestsUtilitiesDockerClient",
    "FlextTestsUtilitiesDockerLifecycle",
    "FlextTestsUtilitiesDockerState",
    "FlextTestsUtilitiesEnforcement",
    "FlextTestsUtilitiesEnvironment",
    "FlextTestsUtilitiesFiles",
    "FlextTestsUtilitiesFixturesDSL",
    "FlextTestsUtilitiesFlextGovernance",
    "FlextTestsUtilitiesFlextHandler",
    "FlextTestsUtilitiesHttp",
    "FlextTestsUtilitiesMatchers",
    "FlextTestsUtilitiesNamespace",
    "FlextTestsUtilitiesPayload",
    "FlextTestsUtilitiesPytest",
    "FlextTestsUtilitiesResult",
    "FlextTestsUtilitiesScratchStorage",
    "FlextTestsUtilitiesTestContext",
)

install_lazy_exports(
    __name__,
    globals(),
    {
        "FlextTestsUtilitiesBase": ".base",
        "FlextTestsUtilitiesConfigHelpers": ".settings",
        "FlextTestsUtilitiesContainerHelpers": ".container",
        "FlextTestsUtilitiesDockerClient": ".docker_client",
        "FlextTestsUtilitiesDockerLifecycle": ".docker_lifecycle",
        "FlextTestsUtilitiesDockerState": ".docker_state",
        "FlextTestsUtilitiesEnforcement": ".enforcement",
        "FlextTestsUtilitiesEnvironment": ".environment",
        "FlextTestsUtilitiesFiles": ".files",
        "FlextTestsUtilitiesFixturesDSL": ".fixtures_dsl",
        "FlextTestsUtilitiesFlextGovernance": ".governance",
        "FlextTestsUtilitiesFlextHandler": ".handler",
        "FlextTestsUtilitiesHttp": ".http",
        "FlextTestsUtilitiesMatchers": ".matchers",
        "FlextTestsUtilitiesNamespace": ".namespace",
        "FlextTestsUtilitiesPayload": ".payload",
        "FlextTestsUtilitiesPytest": ".pytest_surface",
        "FlextTestsUtilitiesResult": ".result",
        "FlextTestsUtilitiesScratchStorage": ".scratch_storage",
        "FlextTestsUtilitiesTestContext": ".testcontext",
    },
    public_exports=__all__,
    deferred_members=(
        "FlextTestsUtilitiesConfigHelpers",
        "FlextTestsUtilitiesContainerHelpers",
        "FlextTestsUtilitiesDockerClient",
        "FlextTestsUtilitiesDockerLifecycle",
        "FlextTestsUtilitiesDockerState",
        "FlextTestsUtilitiesEnforcement",
        "FlextTestsUtilitiesEnvironment",
        "FlextTestsUtilitiesFiles",
        "FlextTestsUtilitiesFixturesDSL",
        "FlextTestsUtilitiesFlextGovernance",
        "FlextTestsUtilitiesFlextHandler",
        "FlextTestsUtilitiesHttp",
        "FlextTestsUtilitiesMatchers",
        "FlextTestsUtilitiesNamespace",
        "FlextTestsUtilitiesPayload",
        "FlextTestsUtilitiesPytest",
        "FlextTestsUtilitiesResult",
        "FlextTestsUtilitiesScratchStorage",
        "FlextTestsUtilitiesTestContext",
    ),
)
