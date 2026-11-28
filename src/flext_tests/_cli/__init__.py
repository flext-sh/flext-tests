# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Tests. Cli package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_tests._cli.docker import FlextTestsCliDocker


__all__: tuple[str, ...] = ("FlextTestsCliDocker",)

install_lazy_exports(
    __name__,
    globals(),
    {"FlextTestsCliDocker": ".docker"},
    public_exports=__all__,
)
