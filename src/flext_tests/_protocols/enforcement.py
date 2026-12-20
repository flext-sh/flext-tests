"""Enforcement protocols for flext_tests.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol, runtime_checkable

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from flext_cli import p


class FlextTestsProtocolsEnforcement:
    """Protocols for enforcement dispatch boundaries."""

    @runtime_checkable
    class NamespaceEnforcer(Protocol):
        """Runtime namespace enforcer contract consumed by test fixtures."""

        # NOTE (multi-agent, mro-wkii.17.21): Result wrapping belongs to the
        # flext-tests boundary; the external enforcer returns its report directly.
        def enforce(self, *, project_names: Sequence[str]) -> p.AttributeProbe:
            """Run namespace enforcement for the selected projects."""
            ...

    @runtime_checkable
    class NamespaceEnforcerFactory(Protocol):
        """Construct the external namespace enforcer boundary."""

        def __call__(
            self,
            *,
            repository_root: Path,
        ) -> FlextTestsProtocolsEnforcement.NamespaceEnforcer:
            """Construct an enforcer for one workspace root."""
            ...


__all__: list[str] = ["FlextTestsProtocolsEnforcement"]
