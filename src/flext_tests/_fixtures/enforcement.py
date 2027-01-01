"""Extracted facade class for enforcement.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_tests._fixtures._enforcement import FlextTestsEnforcementDispatcher


class FlextTestsFixturesEnforcement(FlextTestsEnforcementDispatcher):
    """Facade for enforcement."""


__all__: list[str] = ["FlextTestsFixturesEnforcement"]
