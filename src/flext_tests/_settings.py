"""Runtime settings namespace for FLEXT test services.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import ClassVar

from flext_core import FlextSettings, FlextSettingsConfig, m


class FlextTestsSettings(FlextSettings):
    """FLEXT settings extended with the test runtime namespace."""

    model_config: ClassVar[FlextSettingsConfig.SettingsConfigDict] = (
        FlextSettingsConfig.SettingsConfigDict(
            env_prefix="FLEXT_TESTS_",
            extra="ignore",
        )
    )

    class TestsSettings(m.BaseModel):
        """Namespaced test runtime settings branch."""

    shared_root: Path = m.Field(
        default_factory=lambda: Path(tempfile.gettempdir()),
        description="Root of the state that every checkout and run shares.",
    )
    Tests: TestsSettings = m.Field(
        default_factory=TestsSettings,
        description="Namespaced FLEXT tests settings branch.",
    )


settings: FlextTestsSettings
"""The process-wide validated settings singleton; resolved on first read."""


def __getattr__(name: str) -> FlextTestsSettings:
    """Resolve the settings singleton only when it is read.

    Returns:
        The validated process-wide singleton.

    Raises:
        AttributeError: For any other name.

    """
    if name == "settings":
        return FlextTestsSettings.fetch_global()
    raise AttributeError(name)


__all__: list[str] = ["FlextTestsSettings", "settings"]
