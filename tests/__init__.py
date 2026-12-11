# AUTO-GENERATED FILE — Regenerate with: make check
"""Tests package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_tests import (
        FlextTests,
        FlextTestsCase,
        FlextTestsCli,
        FlextTestsConfig,
        FlextTestsConfigNamespace,
        FlextTestsConstants,
        FlextTestsDocker,
        FlextTestsDomains,
        FlextTestsFiles,
        FlextTestsFlextTestsFixtures,
        FlextTestsModels,
        FlextTestsProtocols,
        FlextTestsServiceBase,
        FlextTestsSettings,
        FlextTestsTypes,
        FlextTestsUtilities,
        FlextTestsUtilitiesFixturesDSL,
        FlextTestsUtilitiesMatchers,
        FlextTestsVersion,
        api,
        config,
        d,
        e,
        h,
        install_local_packages,
        r,
        s,
        settings,
        td,
        tf,
        tk,
        tm,
        x,
    )
    from tests.constants import TestsFlextTestsConstants, c
    from tests.models import TestsFlextTestsModels, m
    from tests.protocols import TestsFlextTestsProtocols, p
    from tests.typings import TestsFlextTestsTypes, t
    from tests.utilities import TestsFlextTestsUtilities, u


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextTests": "flext_tests",
    "FlextTestsCase": "flext_tests",
    "FlextTestsCli": "flext_tests",
    "FlextTestsConfig": "flext_tests",
    "FlextTestsConfigNamespace": "flext_tests",
    "FlextTestsConstants": "flext_tests",
    "FlextTestsDocker": "flext_tests",
    "FlextTestsDomains": "flext_tests",
    "FlextTestsFiles": "flext_tests",
    "FlextTestsFlextTestsFixtures": "flext_tests",
    "FlextTestsModels": "flext_tests",
    "FlextTestsProtocols": "flext_tests",
    "FlextTestsServiceBase": "flext_tests",
    "FlextTestsSettings": "flext_tests",
    "FlextTestsTypes": "flext_tests",
    "FlextTestsUtilities": "flext_tests",
    "FlextTestsUtilitiesFixturesDSL": "flext_tests",
    "FlextTestsUtilitiesMatchers": "flext_tests",
    "FlextTestsVersion": "flext_tests",
    "TestsFlextTestsConstants": ".constants",
    "TestsFlextTestsModels": ".models",
    "TestsFlextTestsProtocols": ".protocols",
    "TestsFlextTestsTypes": ".typings",
    "TestsFlextTestsUtilities": ".utilities",
    "api": "flext_tests",
    "c": ".constants",
    "config": "flext_tests",
    "d": "flext_tests",
    "e": "flext_tests",
    "h": "flext_tests",
    "install_local_packages": "flext_tests",
    "m": ".models",
    "p": ".protocols",
    "r": "flext_tests",
    "s": "flext_tests",
    "settings": "flext_tests",
    "t": ".typings",
    "td": "flext_tests",
    "tf": "flext_tests",
    "tk": "flext_tests",
    "tm": "flext_tests",
    "u": ".utilities",
    "x": "flext_tests",
}
__all__ = (
    "FlextTests",
    "FlextTestsCase",
    "FlextTestsCli",
    "FlextTestsConfig",
    "FlextTestsConfigNamespace",
    "FlextTestsConstants",
    "FlextTestsDocker",
    "FlextTestsDomains",
    "FlextTestsFiles",
    "FlextTestsFlextTestsFixtures",
    "FlextTestsModels",
    "FlextTestsProtocols",
    "FlextTestsServiceBase",
    "FlextTestsSettings",
    "FlextTestsTypes",
    "FlextTestsUtilities",
    "FlextTestsUtilitiesFixturesDSL",
    "FlextTestsUtilitiesMatchers",
    "FlextTestsVersion",
    "TestsFlextTestsConstants",
    "TestsFlextTestsModels",
    "TestsFlextTestsProtocols",
    "TestsFlextTestsTypes",
    "TestsFlextTestsUtilities",
    "api",
    "c",
    "config",
    "d",
    "e",
    "h",
    "install_local_packages",
    "m",
    "p",
    "r",
    "s",
    "settings",
    "t",
    "td",
    "tf",
    "tk",
    "tm",
    "u",
    "x",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
