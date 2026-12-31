# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Tests. Collection package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_tests._collection.config_dependencies import FlextTestsConfigDependencies
    from flext_tests._collection.manifest import FlextTestsCollectionManifest
    from flext_tests._collection.suite_stop import FlextTestsSuiteStop


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextTestsCollectionManifest": ".manifest",
    "FlextTestsConfigDependencies": ".config_dependencies",
    "FlextTestsSuiteStop": ".suite_stop",
}
__all__ = (
    "FlextTestsCollectionManifest",
    "FlextTestsConfigDependencies",
    "FlextTestsSuiteStop",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
