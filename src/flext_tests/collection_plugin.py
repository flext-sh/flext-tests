"""Pytest entry-point plugin enforcing the runner's collection manifest.

The hooks delegate to their owners in this package for registration, manifest
and Markdown accounting, worker coordination, and config dependencies. This
distribution declares the entry point under the name that the flext-infra runner
activates. The config recorder reads the project layout through ``u``, so it loads only
in a session that requests receipts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from importlib.metadata import EntryPoint
from typing import TYPE_CHECKING, ClassVar

import pytest
from flext_infra import c

from flext_tests._collection import FlextTestsCollectionManifest

if TYPE_CHECKING:
    from collections.abc import Generator, Sequence
    from pathlib import Path

    from xdist.workermanage import WorkerController

    from flext_tests import t


class FlextTestsCollectionPlugin:
    """Pytest entry-point plugin for the runner's explicit selection contract."""

    CONFIG_RECORDER: ClassVar[str] = (
        "flext_tests._collection:FlextTestsConfigDependencies"
    )
    "Recorder that only a session with config receipts loads."

    @staticmethod
    def pytest_collectstart(collector: pytest.Collector) -> None:
        """Measure Markdown eligibility before the collector can omit an item."""
        FlextTestsCollectionManifest.markdown_collect_start(collector)

    @staticmethod
    def pytest_itemcollected(item: pytest.Item) -> None:
        """Retain actual Markdown node identities before selector hooks run."""
        FlextTestsCollectionManifest.markdown_item_collected(item)

    @staticmethod
    def pytest_deselected(items: list[pytest.Item]) -> None:
        """Account for selector effects through their public notification."""
        FlextTestsCollectionManifest.markdown_deselected(items)

    @staticmethod
    @pytest.hookimpl(wrapper=True, specname="pytest_runtest_call")
    def pytest_markdown_module(item: pytest.Item) -> Generator[None]:
        """Scope the Markdown SDK's execution module around one test call."""
        yield from FlextTestsCollectionManifest.markdown_module_scope(item)

    @staticmethod
    @pytest.hookimpl(wrapper=True)
    def pytest_runtest_call(item: pytest.Item) -> Generator[None]:
        """Observe the real Markdown runner without replacing its execution."""
        yield from FlextTestsCollectionManifest.markdown_runtest_call(item)

    @staticmethod
    def pytest_addoption(parser: pytest.Parser) -> None:
        """Require explicit activation by the canonical runner."""
        FlextTestsCollectionManifest.collection_add_options(parser)

    @staticmethod
    @pytest.hookimpl(tryfirst=True)
    def pytest_configure(config: pytest.Config) -> None:
        """Record warnings once; Testmon keeps its native in-checkout default."""
        FlextTestsCollectionManifest.collection_configure(config)

    @staticmethod
    def pytest_sessionstart(session: pytest.Session) -> None:
        """Bind config-dependency recording once every conftest has configured."""
        if session.config.getoption(c.Infra.PYTEST_CONFIG_RECEIPTS_OPTION) is None:
            return
        recorder = EntryPoint(
            name="", value=FlextTestsCollectionPlugin.CONFIG_RECORDER, group=""
        ).load()
        recorder.config_dependencies_bind(session.config)

    @classmethod
    @pytest.hookimpl(tryfirst=True)
    def pytest_ignore_collect(
        cls,
        collection_path: Path,
        config: pytest.Config,
    ) -> bool | None:
        """Keep Testmon's stable files collected in the selection collection.

        Returns:
            The veto result of the other plugins, or no opinion.

        """
        return FlextTestsCollectionManifest.collection_keep_stable_files(
            collection_path, config, cls
        )

    @staticmethod
    @pytest.hookimpl(trylast=True)
    def pytest_collection_modifyitems(
        config: pytest.Config,
        items: list[pytest.Item],
    ) -> None:
        """Record the complete inventory ahead of Testmon's deselection."""
        FlextTestsCollectionManifest.collection_record_inventory(config, items)

    @staticmethod
    @pytest.hookimpl(optionalhook=True)
    def pytest_configure_node(node: WorkerController) -> None:
        """Admit each actual native worker into this invocation's inventory."""
        FlextTestsCollectionManifest.collection_configure_node(node)

    @staticmethod
    @pytest.hookimpl(optionalhook=True)
    def pytest_xdist_node_collection_finished(
        node: WorkerController,
        ids: Sequence[str],
    ) -> None:
        """Retain the controller's native node order before test dispatch."""
        FlextTestsCollectionManifest.collection_node_finished(node, ids)

    @staticmethod
    @pytest.hookimpl(optionalhook=True)
    def pytest_testnodedown(
        node: WorkerController,
        error: t.Tests.WorkerDownError,
    ) -> None:
        """Publish one manifest after every admitted worker supplies its facts."""
        FlextTestsCollectionManifest.collection_node_down(node, error)

    @staticmethod
    @pytest.hookimpl(wrapper=True, tryfirst=True)
    def pytest_collection_finish(
        session: pytest.Session,
    ) -> Generator[None]:
        """Validate the selection before xdist publishes worker IDs."""
        yield from FlextTestsCollectionManifest.collection_finish(session)


__all__: list[str] = ["FlextTestsCollectionPlugin"]
