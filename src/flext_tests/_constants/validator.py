"""Test-timing policy constants for flext-tests (data-only facade).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence
    from typing import ClassVar


class FlextTestsConstantsValidator:
    """Slow-budget and near-limit keys of the shared pytest timing policy."""

    ENFORCEMENT_SLOW_TIMEOUT_INI_OPTION: ClassVar[str] = "flext_slow_timeout_seconds"
    """Ini option carrying the config-owned timeout for slow pytest items."""
    ENFORCEMENT_SLOW_REPORT_TITLE: ClassVar[str] = "flext slow tests"
    """Title of the end-of-session section criticizing slow pytest items."""
    ENFORCEMENT_SLOW_NEAR_LIMIT_RATIO: ClassVar[float] = 0.8
    """Share of its budget from which a passed item is near it and fails the session."""
    ENFORCEMENT_SLOW_MARKER: ClassVar[str] = "slow"
    """Marker name declaring one pytest item explicitly slow."""
    ENFORCEMENT_HEAVY_TIER_MARKERS: ClassVar[Sequence[str]] = (
        "integration",
        "e2e",
        "performance",
        "docker",
        "oracle",
        "ldap",
    )
    """Declared heavy tiers and capability markers that run on the slow budget.

    Capability-heavy items provision shared services during setup, so the unit
    budget would expire before the service is usable; they share the
    config-owned slow budget instead of carrying a per-file marker.
    """
    ENFORCEMENT_TIMEOUT_OPTION: ClassVar[str] = "timeout"
    """pytest-timeout option carrying the ordinary per-item limit in seconds."""
    ENFORCEMENT_CALL_PHASE: ClassVar[str] = "call"
    """Report phase whose native duration the slow report measures."""


__all__: list[str] = ["FlextTestsConstantsValidator"]
