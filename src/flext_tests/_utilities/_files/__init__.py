# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Tests. Utilities. Files package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_tests._utilities._files.assertions import (
        FlextTestsUtilitiesFilesAssertions,
    )
    from flext_tests._utilities._files.comparison import (
        FlextTestsUtilitiesFilesComparison,
    )
    from flext_tests._utilities._files.contexts import FlextTestsUtilitiesFilesContexts
    from flext_tests._utilities._files.creation import FlextTestsUtilitiesFilesCreation
    from flext_tests._utilities._files.info import FlextTestsUtilitiesFilesInfo
    from flext_tests._utilities._files.lifecycle import (
        FlextTestsUtilitiesFilesLifecycle,
    )
    from flext_tests._utilities._files.reading import FlextTestsUtilitiesFilesReading
    from flext_tests._utilities._files.size import FlextTestsUtilitiesFilesSize


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextTestsUtilitiesFilesAssertions": ".assertions",
    "FlextTestsUtilitiesFilesComparison": ".comparison",
    "FlextTestsUtilitiesFilesContexts": ".contexts",
    "FlextTestsUtilitiesFilesCreation": ".creation",
    "FlextTestsUtilitiesFilesInfo": ".info",
    "FlextTestsUtilitiesFilesLifecycle": ".lifecycle",
    "FlextTestsUtilitiesFilesReading": ".reading",
    "FlextTestsUtilitiesFilesSize": ".size",
}
__all__ = (
    "FlextTestsUtilitiesFilesAssertions",
    "FlextTestsUtilitiesFilesComparison",
    "FlextTestsUtilitiesFilesContexts",
    "FlextTestsUtilitiesFilesCreation",
    "FlextTestsUtilitiesFilesInfo",
    "FlextTestsUtilitiesFilesLifecycle",
    "FlextTestsUtilitiesFilesReading",
    "FlextTestsUtilitiesFilesSize",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
