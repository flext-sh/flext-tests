# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Tests. Files. Comparison package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_tests._files._comparison.parsing import FlextTestsFilesComparisonParsing


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextTestsFilesComparisonParsing": ".parsing",
}
__all__ = ("FlextTestsFilesComparisonParsing",)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
