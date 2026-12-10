"""Generate the lazy-import contract checks of the project under test.

For every project that declares ``src/<package>/__init__.py`` the plugin adds
one item for ``import <package>`` and one per exported facade letter. Each item
measures its step in a clean child interpreter (ADR-018 "No pre-discovery",
blockers 3 and 4). Authors write nothing: discovery comes from the package's own
``__all__`` and every threshold from ``c.Tests``.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from importlib import import_module
from pathlib import Path

import pytest

from flext_tests import c, u


class FlextTestsLazyContractPlugin:
    """Append the generated contract items to every FLEXT project's session."""

    class Item(pytest.Item):
        """One generated contract check: an import or one facade-letter access."""

        def __init__(
            self,
            *,
            package: str,
            mode: str,
            letter: str,
            timeout: int | None,
            manifest: Path,
            name: str,
            parent: pytest.Session,
        ) -> None:
            """Bind the measured step to a native pytest item."""
            super().__init__(name=name, parent=parent, path=manifest)
            self.package = package
            self.mode = mode
            self.letter = letter
            self.timeout = timeout

        def runtest(self) -> None:
            """Measure in a clean child and raise on the first violated blocker."""
            report = u.Tests.lazy_contract_probe(
                self.package,
                self.mode,
                self.letter,
                timeout=self.timeout,
            )
            u.Tests.lazy_contract_assert(self.mode, self.package, self.letter, report)

        def reportinfo(self) -> tuple[Path, None, str]:
            """Locate the item at the project manifest.

            Returns:
                The manifest path, no line and the item name.

            """
            return self.path, None, self.name

    @staticmethod
    def pytest_collection_modifyitems(
        session: pytest.Session,
        config: pytest.Config,
        items: list[pytest.Item],
    ) -> None:
        """Append one item per import and facade letter, discovered from the package."""
        if any("::" in arg or arg.endswith(".py") for arg in config.args):
            return
        root = config.rootpath
        manifest = root / c.PYPROJECT_FILENAME
        if not manifest.is_file():
            return
        package = (
            u
            .build_project_metadata(root, u.read_project_document_cached(root))
            .project.name.replace("-", "_")
        )
        if not (
            root
            / c.Tests.LAZY_CONTRACT_SOURCE_DIR
            / package
            / c.Tests.LAZY_CONTRACT_PACKAGE_INIT
        ).is_file():
            return
        dispatcher = import_module(c.Tests.ENFORCEMENT_DISPATCHER_MODULE)
        budget = dispatcher.FlextTestsEnforcementDispatcher.slow_budget_seconds(config)
        timeout = None if budget is None else int(budget)
        letters = u.Tests.lazy_contract_probe(
            package,
            c.Tests.LAZY_CONTRACT_PROBE_DISCOVER,
            timeout=timeout,
        ).facade_letters
        steps = (
            (c.Tests.LAZY_CONTRACT_IMPORT_ITEM_ID, c.Tests.LAZY_CONTRACT_PROBE_IMPORT, ""),
            *(
                (letter, c.Tests.LAZY_CONTRACT_PROBE_LETTER, letter)
                for letter in letters
            ),
        )
        for identifier, mode, letter in steps:
            item = FlextTestsLazyContractPlugin.Item.from_parent(
                session,
                name=f"{c.Tests.LAZY_CONTRACT_ITEM_PREFIX}[{package}::{identifier}]",
                package=package,
                mode=mode,
                letter=letter,
                timeout=timeout,
                manifest=manifest,
            )
            item.add_marker(c.Tests.LAZY_CONTRACT_SLOW_MARKER)
            items.append(item)


__all__: list[str] = ["FlextTestsLazyContractPlugin"]
