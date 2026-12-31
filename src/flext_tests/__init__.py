# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Tests package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_cli import d, e, h, r, x

    from flext_tests.__version__ import (
        FlextTestsVersion,
        __author__,
        __author_email__,
        __description__,
        __license__,
        __title__,
        __url__,
        __version__,
        __version_info__,
    )
    from flext_tests._config import FlextTestsConfig, FlextTestsConfigNamespace, config
    from flext_tests._settings import FlextTestsSettings, settings
    from flext_tests._utilities import (
        FlextTestsUtilitiesFixturesDSL,
        FlextTestsUtilitiesMatchers,
    )
    from flext_tests.api import FlextTests, api
    from flext_tests.base import FlextTestsServiceBase, s
    from flext_tests.case import FlextTestsCase
    from flext_tests.cli import FlextTestsCli, main
    from flext_tests.collection_plugin import FlextTestsCollectionPlugin
    from flext_tests.constants import FlextTestsConstants, c
    from flext_tests.docker import FlextTestsDocker, tk
    from flext_tests.domains import FlextTestsDomains, td
    from flext_tests.files import FlextTestsFiles, tf
    from flext_tests.fixtures import FlextTestsFlextTestsFixtures
    from flext_tests.models import FlextTestsModels, m
    from flext_tests.protocols import FlextTestsProtocols, p
    from flext_tests.pytest_bootstrap import install_local_packages
    from flext_tests.singer_target import FlextTestsSingerTargetContract
    from flext_tests.tmatchers import tm
    from flext_tests.typings import FlextTestsTypes, t
    from flext_tests.utilities import FlextTestsUtilities, u


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextTests": ".api",
    "FlextTestsCase": ".case",
    "FlextTestsCli": ".cli",
    "FlextTestsCollectionPlugin": ".collection_plugin",
    "FlextTestsConfig": "._config",
    "FlextTestsConfigNamespace": "._config",
    "FlextTestsConstants": ".constants",
    "FlextTestsDocker": ".docker",
    "FlextTestsDomains": ".domains",
    "FlextTestsFiles": ".files",
    "FlextTestsFlextTestsFixtures": ".fixtures",
    "FlextTestsModels": ".models",
    "FlextTestsProtocols": ".protocols",
    "FlextTestsServiceBase": ".base",
    "FlextTestsSettings": "._settings",
    "FlextTestsSingerTargetContract": ".singer_target",
    "FlextTestsTypes": ".typings",
    "FlextTestsUtilities": ".utilities",
    "FlextTestsUtilitiesFixturesDSL": "._utilities",
    "FlextTestsUtilitiesMatchers": "._utilities",
    "FlextTestsVersion": ".__version__",
    "__author__": ".__version__",
    "__author_email__": ".__version__",
    "__description__": ".__version__",
    "__license__": ".__version__",
    "__title__": ".__version__",
    "__url__": ".__version__",
    "__version__": ".__version__",
    "__version_info__": ".__version__",
    "api": ".api",
    "c": ".constants",
    "config": "._config",
    "d": "flext_cli",
    "e": "flext_cli",
    "h": "flext_cli",
    "install_local_packages": ".pytest_bootstrap",
    "m": ".models",
    "main": ".cli",
    "p": ".protocols",
    "r": "flext_cli",
    "s": ".base",
    "settings": "._settings",
    "t": ".typings",
    "td": ".domains",
    "tf": ".files",
    "tk": ".docker",
    "tm": ".tmatchers",
    "u": ".utilities",
    "x": "flext_cli",
}
__all__ = (
    "FlextTests",
    "FlextTestsCase",
    "FlextTestsCli",
    "FlextTestsCollectionPlugin",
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
    "FlextTestsSingerTargetContract",
    "FlextTestsTypes",
    "FlextTestsUtilities",
    "FlextTestsUtilitiesFixturesDSL",
    "FlextTestsUtilitiesMatchers",
    "FlextTestsVersion",
    "__author__",
    "__author_email__",
    "__description__",
    "__license__",
    "__title__",
    "__url__",
    "__version__",
    "__version_info__",
    "api",
    "c",
    "config",
    "d",
    "e",
    "h",
    "install_local_packages",
    "m",
    "main",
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
