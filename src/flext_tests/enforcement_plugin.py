"""Lightweight class-object ``pytest11`` timing adapter.

Entry-point discovery precedes coverage measurement. Only lifecycle hooks
resolve the dispatcher; loading this plugin imports no fixture module. It owns
the slow budget, the per-item durations and the near-limit gate, and can be
disabled by name (``-p no:flext_tests.enforcement_plugin``).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_tests import _constants
from flext_tests._fixtures import _enforcement

if TYPE_CHECKING:
    import pytest


class FlextTestsEnforcementPlugin:
    """Native pytest hooks registered before option parsing by pytest11."""

    @staticmethod
    def pytest_addoption(parser: pytest.Parser) -> None:
        """Register the config-owned slow-budget ini option."""
        parser.addini(
            _constants.FlextTestsConstantsValidator.ENFORCEMENT_SLOW_TIMEOUT_INI_OPTION,
            "Config-owned timeout in seconds for items explicitly marked slow.",
            default="",
        )

    @staticmethod
    def pytest_collection_modifyitems(
        config: pytest.Config,
        items: list[pytest.Item],
    ) -> None:
        """Apply the config-owned slow budget to the collected items."""
        dispatcher = _enforcement.FlextTestsEnforcementDispatcher
        dispatcher.apply_slow_budget(config, items)

    @staticmethod
    def pytest_runtest_logreport(report: pytest.TestReport) -> None:
        """Record native call durations for the slow-test report."""
        dispatcher = _enforcement.FlextTestsEnforcementDispatcher
        dispatcher.record_duration(report)

    @staticmethod
    def pytest_sessionstart(session: pytest.Session) -> None:
        """Expose the session config for duration recording."""
        dispatcher = _enforcement.FlextTestsEnforcementDispatcher
        dispatcher.session_config = session.config

    @staticmethod
    def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
        """Delegate the near-limit gate."""
        dispatcher = _enforcement.FlextTestsEnforcementDispatcher
        dispatcher.session_finish(session, exitstatus)

    @staticmethod
    def pytest_terminal_summary(
        terminalreporter: pytest.TerminalReporter,
        exitstatus: int,
        config: pytest.Config,
    ) -> None:
        """Delegate the slow-test report."""
        _ = exitstatus
        dispatcher = _enforcement.FlextTestsEnforcementDispatcher
        dispatcher.slow_report(terminalreporter, config)


__all__: list[str] = []
