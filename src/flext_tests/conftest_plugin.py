"""Pytest plugin registering the canonical fixture modules' class objects.

The installed ``pytest11`` entry point targets ``FlextTestsConftestPlugin``
directly and registers its static hooks before configuration. Shared fixtures
register automatically; projects do not copy plugin wiring.
The same plugin applies config-owned slow budgets independently of the
timing plugin, which consumers may disable by name.
``session_runtime`` lazily provisions one
physical locked consumer per worker, with exclusive, isolated case leases.
Markdown code blocks are executed by pytest-markdown-docs; there is no local
markdown rule fallback.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, MutableMapping
from importlib.metadata import EntryPoint
from typing import TYPE_CHECKING, ClassVar

from flext_tests._constants import FlextTestsConstantsValidator
from flext_tests._fixtures._enforcement import FlextTestsEnforcementDispatcher

if TYPE_CHECKING:
    import pytest


class FlextTestsConftestPlugin:
    """Native pytest plugin object loaded directly by the installed entry point."""

    FIXTURE_OWNERS: ClassVar[tuple[str, ...]] = (
        "flext_tests._fixtures:FlextTestsSettingsFixtures",
        "flext_tests._fixtures:FlextTestsNamespaceFixtures",
        "flext_tests._fixtures:FlextTestsScratchStoragePlugin",
        "flext_tests._fixtures:FlextTestsFixtureTreesFixtures",
    )
    CAPABILITY_OWNER: ClassVar[str] = "flext_tests._fixtures:FlextTestsCapabilityPlugin"
    "Plugins that load after coverage starts, as native entry-point references."

    @staticmethod
    def pytest_addoption(parser: pytest.Parser) -> None:
        """Register shared runner configuration before pytest validates it."""
        parser.addini(
            FlextTestsConstantsValidator.ENFORCEMENT_SLOW_TIMEOUT_INI_OPTION,
            "Config-owned timeout in seconds for items explicitly marked slow.",
            default="",
        )

    @staticmethod
    def pytest_collection_modifyitems(
        config: pytest.Config,
        items: list[pytest.Item],
    ) -> None:
        """Apply the shared slow policy through its existing timing owner."""
        dispatcher = FlextTestsEnforcementDispatcher
        dispatcher.apply_slow_budget(config, items)

    @staticmethod
    def publish[TBinding](
        *,
        module_globals: MutableMapping[str, TBinding],
        bindings: Mapping[str, TBinding],
    ) -> None:
        """Publish explicit class-owned bindings on their original pytest module.

        Called during module execution, before pytest registers the conftest.
        Actual fixture descriptors and hook callables retain their native identity;
        the original module path, not a globally registered class plugin, continues
        to own directory visibility. No members are discovered or copied implicitly.
        """
        module_globals.update(bindings)

    @staticmethod
    def pytest_configure(config: pytest.Config) -> None:
        """Register the declared fixture owners after coverage starts.

        Raises:
            ValueError: If a required fixture plugin is blocked.

        """
        manager = config.pluginmanager
        for reference in FlextTestsConftestPlugin.FIXTURE_OWNERS:
            owner = EntryPoint(name="", value=reference, group="").load()
            name = owner.__module__
            if isinstance(manager.get_plugin(name), owner):
                continue
            if manager.register(owner(), name) is None:
                msg = f"required fixture plugin is blocked: {name}"
                raise ValueError(msg)
        capability = EntryPoint(
            name="", value=FlextTestsConftestPlugin.CAPABILITY_OWNER, group=""
        ).load()
        if not manager.hasplugin(capability.__module__):
            manager.register(capability(), capability.__module__)


# The optional timing adapter owns the duration and near-limit hooks; the
# shared slow budget also belongs to this always-loaded plugin. The plugin
# class registers each canonical fixture owner instance during
# ``pytest_configure``. It must not expose ``pytest_plugins``: pytest
# processes that declaration while loading the ``pytest11`` entry point,
# before pytest-cov starts measuring the product package.

# The pytest11 object target owns hooks, not the package's public facade.
__all__: list[str] = []
