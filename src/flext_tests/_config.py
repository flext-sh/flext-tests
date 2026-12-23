"""FlextTestsConfig — frozen config singleton for flext-tests (ADR-005 §7).

Model-less: business rules live in ``config/*.yaml`` under the ``Tests:`` key and
are exposed through the open ``config.Tests`` namespace (``extra="allow"``), with
no per-domain model. Access is ``config.Tests.<domain>[<key>...]``.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Annotated

from flext_cli import FlextCliConfig, m


class FlextTestsConfigNamespace(m.BaseModel):
    """Open, frozen namespace exposing every ``config/*.yaml`` domain."""

    model_config = m.ConfigDict(extra="allow", frozen=True)


class FlextTestsConfig(FlextCliConfig):
    """Tests config auto-loaded model-less from ``config/*.yaml``."""

    Tests: Annotated[
        FlextTestsConfigNamespace,
        m.Field(
            description="Open namespace exposing ``config/*.yaml`` under ``Tests``.",
        ),
    ] = FlextTestsConfigNamespace()


config: FlextTestsConfig
"""The process-wide frozen config singleton; resolved on first read."""


def __getattr__(name: str) -> FlextTestsConfig:
    """Resolve the config singleton only when it is read.

    Returns:
        The validated process-wide singleton.

    Raises:
        AttributeError: For any other name.

    """
    if name == "config":
        return FlextTestsConfig.fetch_global()
    raise AttributeError(name)


__all__: list[str] = ["FlextTestsConfig", "FlextTestsConfigNamespace", "config"]
