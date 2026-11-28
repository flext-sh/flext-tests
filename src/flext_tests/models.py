# AUTO-GENERATED FILE — Regenerate with: make check
"""Models for FLEXT tests.

Provides FlextTestsModels, extending m with test-specific model definitions
for factories, test data, and test infrastructure.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, TypeAlias

from flext_cli import FlextCliModels

from flext_tests._models import (
    FlextTestsModelsDocker,
    FlextTestsModelsFilesystem,
    FlextTestsModelsFlextBase,
    FlextTestsModelsHttp,
    FlextTestsModelsMatchers,
    FlextTestsModelsNamespace,
    FlextTestsModelsSpec,
    FlextTestsModelsValidator,
)


class FlextTestsModels(FlextCliModels):
    """Test models extending m with test-specific factory models."""

    class Tests(
        FlextTestsModelsFlextBase,
        FlextTestsModelsDocker,
        FlextTestsModelsFilesystem,
        FlextTestsModelsHttp,
        FlextTestsModelsMatchers,
        FlextTestsModelsNamespace,
        FlextTestsModelsSpec,
        FlextTestsModelsValidator,
    ):
        """Test-specific models namespace."""

        if TYPE_CHECKING:
            MatchRule: TypeAlias = FlextTestsModelsMatchers.MatchRule
            Chain: TypeAlias = FlextTestsModelsMatchers.Chain


m = FlextTestsModels
__all__: list[str] = ["FlextTestsModels", "m"]
