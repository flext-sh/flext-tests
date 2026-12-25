"""Public facade import regressions.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys
from importlib import import_module
from importlib.metadata import distribution
from pathlib import Path

import pytest
from flext_infra import FlextInfraTestRunner, config
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

import flext_tests
from tests import (
    FlextTestsCase,
    FlextTestsModels,
    FlextTestsUtilities,
    c,
    d,
    e,
    h,
    m,
    r,
    t,
    tf,
    tk,
    tm,
    u,
    x,
)


class TestsFlextTestsPublicFacade:
    """Tests for ``FlextTestsPublicFacade``."""

    class Tests:
        """flext-tests public facade test namespace."""

    @staticmethod
    def test_models_and_utilities_import_together() -> None:
        """Test models and utilities import together.

        The ``tests`` facade deliberately enriches the public models and
        utilities; the letters must resolve to subclasses of the public
        families, keeping both facades importable side by side.

        """
        tm.ok(FlextTestsModels in m.__mro__)
        tm.ok(FlextTestsUtilities in u.__mro__)

    @staticmethod
    def test_selected_enforcement_plugin_uses_its_declared_identity(
        pytestconfig: t.Tests.Config,
    ) -> None:
        """Test selected enforcement plugin uses its declared identity."""
        plugin = config.Infra.tooling.tools.pytest.enforcement_plugin
        root = Path(__file__).resolve().parents[2]
        metadata = u.build_project_metadata(root, u.read_project_document_cached(root))
        (entry,) = (
            entry
            for entry in distribution(metadata.project.name).entry_points
            if entry.group == "pytest11" and entry.name == plugin
        )
        tm.that(
            pytestconfig.pluginmanager.get_plugin(plugin) is entry.load(),
            eq=True,
        )

    @staticmethod
    def test_plugin_configure_hooks_keep_their_registered_class_owners(
        pytestconfig: t.Tests.Config,
    ) -> None:
        """Declared pytest11 class hooks run without competing for root exports."""
        root = Path(__file__).resolve().parents[2]
        metadata = u.build_project_metadata(root, u.read_project_document_cached(root))
        document = tm.ok(u.Cli.toml_read_json(root / c.PYPROJECT_FILENAME))
        declared = u.Cli.toml_mapping_path(
            document,
            ("project", "entry-points", "pytest11"),
        )
        if declared is None:
            pytest.fail("The project must declare its pytest11 plugin objects")
        entries = {
            entry.name: entry
            for entry in distribution(metadata.project.name).entry_points
            if entry.group == "pytest11"
        }
        tm.that({name: entry.value for name, entry in entries.items()}, eq=declared)
        configure = {
            hook.plugin_name: hook.plugin
            for hook in pytestconfig.hook.pytest_configure.get_hookimpls()
            if hook.plugin_name in entries
        }
        tm.ok(bool(configure))
        for name, plugin in configure.items():
            tm.ok(plugin is entries[name].load())
        tm.fail("pytest_configure" in flext_tests.__all__)

    @staticmethod
    def test_tests_constants_publish_the_pytest_surface() -> None:
        """c.Tests publishes the pytest constants from pytest itself."""
        tm.that(
            (
                c.Tests.MARK is pytest.mark,
                c.Tests.ExitCode is pytest.ExitCode,
                c.Tests.FixtureLookupError is pytest.FixtureLookupError,
                c.Tests.UsageError is pytest.UsageError,
            ),
            eq=(True, True, True, True),
        )

    @staticmethod
    def test_tests_types_name_the_pytest_classes() -> None:
        """t.Tests resolves to the classes pytest itself exposes."""
        tm.that(
            (
                t.Tests.Config.__value__ is pytest.Config,
                t.Tests.Pytester.__value__ is pytest.Pytester,
                t.Tests.Session.__value__ is pytest.Session,
            ),
            eq=(True, True, True),
        )

    @staticmethod
    def test_consumer_facade_imports_without_container_lifecycle() -> None:
        """Test consumer facade imports without container lifecycle."""
        for name, exported in (
            ("FlextTestsCase", FlextTestsCase),
            ("d", d),
            ("e", e),
            ("h", h),
            ("r", r),
            ("tf", tf),
            ("tk", tk),
            ("tm", tm),
            ("x", x),
        ):
            tm.ok(exported is getattr(flext_tests, name))

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.parametrize(
        ("module_name", "distribution_name"),
        [
            ("docker", "docker"),
            ("python_on_whales", "python-on-whales"),
            ("flext_cli", "flext-cli"),
            ("flext_core", "flext-core"),
            ("flext_infra", "flext-infra"),
            ("pytest", "pytest"),
        ],
    )
    def test_facade_runtime_imports_are_direct_unconditional_dependencies(
        module_name: str,
        distribution_name: str,
    ) -> None:
        """Test facade runtime imports are direct unconditional dependencies."""
        root = Path(__file__).resolve().parents[2]
        document = u.read_project_document_cached(root)
        metadata = u.build_project_metadata(root, document)
        requirements = {
            canonicalize_name(requirement.name): requirement
            for value in metadata.project.dependencies
            for requirement in (Requirement(value),)
        }
        name = canonicalize_name(distribution_name)
        tm.ok(name in requirements)
        tm.that(requirements[name].marker, eq=None)
        import_module(module_name)
        tm.ok(module_name in sys.modules)
