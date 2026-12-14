"""Enforcement protocols for flext_tests.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, ClassVar, Protocol, Self, runtime_checkable

if TYPE_CHECKING:
    from collections.abc import Sequence


if TYPE_CHECKING:
    from pathlib import Path

    import pytest
    from flext_cli import p

    from flext_tests import m
    from flext_tests._protocols import FlextTestsProtocolsValidator


class FlextTestsProtocolsEnforcement:
    """Protocols for enforcement dispatch boundaries."""

    @runtime_checkable
    class PytestNode(Protocol):
        """Public structural view that every pytest node satisfies."""

        @property
        def nodeid(self) -> str:
            """Node identifier."""
            ...

    @runtime_checkable
    class NodeFactory[T](Protocol):
        """Typed ``from_parent`` contract; pytest leaves its ``**kw`` unannotated."""

        def __call__(
            self,
            parent: FlextTestsProtocolsEnforcement.PytestNode,
            **kw: str | m.Tests.EnforcementViolation,
        ) -> T:
            """Construct a node through pytest's public node factory."""
            ...

    class TypedNode:
        """Record the typed factory; at runtime pytest's own resolves via MRO."""

        if TYPE_CHECKING:
            from_parent: ClassVar[FlextTestsProtocolsEnforcement.NodeFactory[Self]]

    class EnforcementBuilder(ABC):
        """Callable contract implemented by enforcement contribution builders."""

        @abstractmethod
        def __call__(
            self,
            session: pytest.Session,
            cfg: FlextTestsProtocolsValidator.EnforcementDispatcherConfig,
            rule: FlextTestsProtocolsValidator.EnforcementRuleSpec,
            context: FlextTestsProtocolsValidator.EnforcementBuildContext,
        ) -> list[pytest.Item]:
            """Build pytest items for one enforcement rule."""
            ...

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

    @runtime_checkable
    class EnforcementScanFinding(Protocol):
        """One rule-engine finding, as the enforcement dispatcher reads it."""

        @property
        def rule_id(self) -> str:
            """Rule that produced the finding."""
            ...

        @property
        def repository(self) -> str:
            """Project whose tree holds the finding."""
            ...

        @property
        def file(self) -> Path:
            """Workspace-relative finding path."""
            ...

        @property
        def text(self) -> str:
            """Exact matched source text."""
            ...

        @property
        def severity(self) -> str:
            """Severity supplied by the native rule result."""
            ...

        @property
        def message(self) -> str | None:
            """Native finding message, when supplied by the producer."""
            ...

    @runtime_checkable
    class EnforcementScanReport(Protocol):
        """Rule-engine findings consumed by the enforcement dispatcher.

        The engine's report satisfies it structurally, so the shared test
        models never import the engine's model family to type this field.
        """

        @property
        def entries(
            self,
        ) -> Sequence[FlextTestsProtocolsEnforcement.EnforcementScanFinding]:
            """Every finding in stable order."""
            ...


__all__: list[str] = ["FlextTestsProtocolsEnforcement"]
