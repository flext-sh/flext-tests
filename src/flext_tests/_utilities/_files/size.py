"""Test-domain file helpers (size formatting only).

Format detection lives in the ``u.Cli`` canonical helpers; no I/O lives here.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_tests


class FlextTestsUtilitiesFilesSize:
    """Test-only file size helpers; size formatting has no ``u.Cli`` twin."""

    # NOTE (multi-agent): format_size moved here from c.Tests constants facet
    # (declaration purity - constants must not hold formatting behavior; mro-i6nq.11).
    @staticmethod
    def format_size(size: int) -> str:
        """Format a byte size in human-readable units (e.g. "1.2 KB").

        Returns:
            The resulting ``str``.

        """
        value = size
        for unit in flext_tests.c.Tests.SIZE_UNITS:
            if value < flext_tests.c.Tests.SIZE_THRESHOLD:
                return f"{value:.1f} {unit}" if unit != "B" else f"{value} {unit}"
            value //= flext_tests.c.Tests.SIZE_THRESHOLD
        return f"{value:.1f} PB"


__all__: list[str] = ["FlextTestsUtilitiesFilesSize"]
