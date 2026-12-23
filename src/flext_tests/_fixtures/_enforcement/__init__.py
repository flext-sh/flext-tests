# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Tests. Fixtures. Enforcement package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_tests._fixtures._enforcement.dispatcher import (
        FlextTestsEnforcementDispatcher,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextTestsEnforcementDispatcher": ".dispatcher",
}
__all__ = ("FlextTestsEnforcementDispatcher",)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
