"""Behavioral coverage for the collection plugin that the test runner activates.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from importlib.metadata import distribution

import pytest
from flext_infra import c, m

from tests import t, tm, u


class TestsFlextTestsCollectionPlugin:
    """The installed plugin serves the options that the runner passes."""

    @staticmethod
    def _run(pytester: t.Tests.Pytester, *options: str) -> t.Tests.RunResult:
        """Run a nested pytest whose only external plugin is the collection one.

        Returns:
            The native pytest result.

        """
        pytester.makepyfile(
            test_sample=(
                "def test_first() -> None:\n    assert True\n\n"
                "def test_second() -> None:\n    assert True\n"
            )
        )
        with u.Tests.env_vars_context(
            {"PYTEST_DISABLE_PLUGIN_AUTOLOAD": c.ParserBooleanToken.ONE},
            vars_to_clear=("PYTEST_ADDOPTS",),
        ):
            return pytester.runpython_c(
                "import sys\n"
                "import pytest\n"
                "from flext_tests import FlextTestsCollectionPlugin\n"
                f"sys.exit(pytest.main({['-v', *options]!r},"
                " plugins=[FlextTestsCollectionPlugin]))\n"
            )

    @staticmethod
    def test_this_distribution_declares_the_name_the_runner_activates() -> None:
        """This distribution declares the entry the runner activates by name."""
        (plugin,) = distribution("flext-tests").entry_points.select(
            group=c.Infra.PYTEST_PLUGIN_ENTRY_POINT_GROUP,
            name=c.Infra.PYTEST_COLLECTION_PLUGIN,
        )
        tm.that(plugin.load().pytest_addoption.__module__, eq=plugin.module)

    @pytest.mark.slow
    def test_requested_manifest_lists_the_collected_items(
        self, pytester: t.Tests.Pytester
    ) -> None:
        """The session publishes the node IDs it collected, in order."""
        target = pytester.path / "manifest.json"
        result = self._run(
            pytester,
            "--collect-only",
            f"{c.Infra.PYTEST_COLLECTION_MANIFEST_OPTION}={target}",
        )
        tm.that(result.ret, eq=pytest.ExitCode.OK)
        manifest = m.Infra.PytestCollectionManifest.model_validate_json(
            target.read_text(encoding=c.DEFAULT_ENCODING)
        )
        tm.that(
            manifest.node_ids,
            eq=("test_sample.py::test_first", "test_sample.py::test_second"),
        )

    @pytest.mark.slow
    @pytest.mark.parametrize(
        ("names", "status"),
        [
            (("test_second", "test_first"), pytest.ExitCode.OK),
            (("test_first",), pytest.ExitCode.INTERNAL_ERROR),
        ],
        ids=["same-items", "missing-item"],
    )
    def test_selected_manifest_orders_or_refuses_the_collection(
        self,
        pytester: t.Tests.Pytester,
        names: tuple[str, ...],
        status: pytest.ExitCode,
    ) -> None:
        """The session follows the selected order and refuses another set."""
        selected = pytester.path / "selected.json"
        node_ids = tuple(f"test_sample.py::{name}" for name in names)
        selected.write_text(
            m.Infra.PytestCollectionManifest(node_ids=node_ids).model_dump_json(),
            encoding=c.DEFAULT_ENCODING,
        )
        result = self._run(
            pytester, f"{c.Infra.PYTEST_SELECTED_COLLECTION_OPTION}={selected}"
        )
        tm.that(result.ret, eq=status)
        if status == pytest.ExitCode.OK:
            result.stdout.fnmatch_lines([f"{node_id} PASSED*" for node_id in node_ids])

    @pytest.mark.slow
    @pytest.mark.parametrize(
        ("owner", "publish"),
        [
            ("__init__.py", "Root"),
            ("__init__.py", "Root.fetch_global()"),
            ("owner_config.py", "Root.fetch_global()"),
        ],
        ids=["class", "instance", "lazy"],
    )
    def test_requested_receipts_hold_one_digest_per_config_leaf(
        self, pytester: t.Tests.Pytester, owner: str, publish: str
    ) -> None:
        """A package config published in any supported form yields leaf receipts."""
        package = pytester.path / c.Infra.DEFAULT_SRC_DIR / "receipt_sample"
        packaged_config = package / c.CONFIG_DIR_NAME
        packaged_config.mkdir(parents=True)
        pytester.makepyprojecttoml(
            '[project]\nname = "receipt-sample"\nversion = "0.1.0"\n'
            f'dependencies = ["{c.Infra.PKG_CORE}"]\n'
            '[tool.pytest.ini_options]\npythonpath = ["src"]\n'
        )
        (packaged_config / "sample.yaml").write_text(
            "alpha: 7\nbeta: 11\n", encoding=c.DEFAULT_ENCODING
        )
        (package / c.Infra.INIT_PY).write_text(
            "from flext_core.lazy import install_lazy_exports\n\n"
            "_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = "
            "{'config': '.owner_config'}\n"
            "__all__ = ('config',)\n\n"
            "install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)\n",
            encoding=c.DEFAULT_ENCODING,
        )
        (package / owner).write_text(
            "from flext_core import FlextConfig\n\n"
            "class Root(FlextConfig):\n    alpha: int\n    beta: int\n\n"
            f"config = {publish}\n",
            encoding=c.DEFAULT_ENCODING,
        )
        receipts = pytester.path / "receipts"
        result = self._run(
            pytester, f"{c.Infra.PYTEST_CONFIG_RECEIPTS_OPTION}={receipts}"
        )
        tm.that(result.ret, eq=pytest.ExitCode.OK)
        digests = {
            path.name.removesuffix(c.Infra.PYTEST_CONFIG_RECEIPT_SUFFIX): (
                path.read_text(encoding=c.DEFAULT_ENCODING)
            )
            for path in receipts.iterdir()
        }
        tm.that(set(digests), eq={"alpha", "beta"})
        tm.that(digests["alpha"], ne=digests["beta"])
