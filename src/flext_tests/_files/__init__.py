# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Tests. Files package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_tests._files.assertions import FlextTestsFilesAssertions
    from flext_tests._files.comparison import FlextTestsFilesComparison
    from flext_tests._files.contexts import FlextTestsFilesContexts
    from flext_tests._files.creation import FlextTestsFilesCreation
    from flext_tests._files.info import FlextTestsFilesInfo
    from flext_tests._files.lifecycle import FlextTestsFilesLifecycle
    from flext_tests._files.reading import FlextTestsFilesReading
    from flext_tests._files.size import FlextTestsFilesSize


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextTestsFilesAssertions": ".assertions",
    "FlextTestsFilesComparison": ".comparison",
    "FlextTestsFilesContexts": ".contexts",
    "FlextTestsFilesCreation": ".creation",
    "FlextTestsFilesInfo": ".info",
    "FlextTestsFilesLifecycle": ".lifecycle",
    "FlextTestsFilesReading": ".reading",
    "FlextTestsFilesSize": ".size",
}
__all__ = (
    "FlextTestsFilesAssertions",
    "FlextTestsFilesComparison",
    "FlextTestsFilesContexts",
    "FlextTestsFilesCreation",
    "FlextTestsFilesInfo",
    "FlextTestsFilesLifecycle",
    "FlextTestsFilesReading",
    "FlextTestsFilesSize",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
