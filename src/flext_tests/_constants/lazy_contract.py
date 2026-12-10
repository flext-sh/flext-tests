"""Lazy-import contract constants of the generated plugin check (data-only facade).

ADR-018 "No pre-discovery" blockers 3 and 4: ``import pkg`` loads no part
module and no third-party library, the first access to a facade letter loads no
heavy runtime library, no stand-in is ever built, and the parts a letter
imports are exactly the owners it uses.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import ClassVar


class FlextTestsConstantsLazyContract:
    """Thresholds and probe grammar of the generated lazy-import contract."""

    LAZY_CONTRACT_PLUGIN_MODULE: ClassVar[str] = "flext_tests._fixtures.lazy_contract"
    """Module owning the contract plugin and its registration name."""
    LAZY_CONTRACT_PROBE_FILE: ClassVar[str] = "lazy_contract_probe.py"
    """Stdlib-only script, beside the plugin, a clean child interpreter runs by path."""
    LAZY_CONTRACT_FACADE_LETTER_PATTERN: ClassVar[str] = r"^[a-z]$"
    """Export names that are facade letters (``c``, ``t``, ``p``, ``m``, ``u``...)."""
    LAZY_CONTRACT_FIRST_ACCESS_FORBIDDEN_MODULES: ClassVar[Sequence[str]] = (
        "pydantic_settings",
        "asyncio",
        "ssl",
    )
    """Libraries the first access to any facade letter must not load."""
    LAZY_CONTRACT_STAND_IN_TYPE_NAMES: ClassVar[Sequence[str]] = (
        "FlextLazyMember",
        "FlextLazyInstance",
    )
    """Pre-discovery stand-in classes whose live instance count must stay zero."""
    LAZY_CONTRACT_ALLOWED_IMPORT_PREFIXES: ClassVar[Sequence[str]] = ("flext_",)
    """Top-level names ``import pkg`` may load besides the standard library."""
    LAZY_CONTRACT_PROBE_IMPORT: ClassVar[str] = "import"
    """Probe mode measuring ``import pkg`` alone."""
    LAZY_CONTRACT_PROBE_LETTER: ClassVar[str] = "letter"
    """Probe mode measuring ``import pkg`` followed by one letter access."""
    LAZY_CONTRACT_PROBE_DISCOVER: ClassVar[str] = "discover"
    """Probe mode listing the facade letters the package exports."""
    LAZY_CONTRACT_ITEM_PREFIX: ClassVar[str] = "lazy_contract"
    """Name of every generated contract item; the parameter id follows in brackets."""
    LAZY_CONTRACT_IMPORT_ITEM_ID: ClassVar[str] = "import"
    """Parameter id of the item measuring ``import pkg``."""
    LAZY_CONTRACT_PACKAGE_INIT: ClassVar[str] = "__init__.py"
    """File whose presence marks the package under test."""
    LAZY_CONTRACT_SLOW_MARKER: ClassVar[str] = "slow"
    """Marker putting each generated item on the config-owned slow budget."""
    LAZY_CONTRACT_SOURCE_DIR: ClassVar[str] = "src"
    """Directory under the project root holding the package under test."""


__all__: list[str] = ["FlextTestsConstantsLazyContract"]
