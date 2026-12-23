"""Timing dispatcher behind the ``flext_tests.enforcement_plugin`` pytest plugin.

It owns the config-owned slow budget, the per-item call durations and the
near-limit gate with its terminal report. The module stays import-light: it
reads only the timing constants, so every pytest process starts without
importing the full facade tree.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

import pytest

from flext_tests import _constants

if TYPE_CHECKING:
    from typing import ClassVar


class FlextTestsEnforcementDispatcher:
    """Run the slow-budget, duration and near-limit hook bodies."""

    stash_budgeted: ClassVar[pytest.StashKey[bool]] = pytest.StashKey()
    stash_slow_limit: ClassVar[pytest.StashKey[float | None]] = pytest.StashKey()
    stash_durations: ClassVar[pytest.StashKey[dict[str, tuple[float, bool]]]] = (
        pytest.StashKey()
    )
    session_config: ClassVar[pytest.Config | None] = None

    @staticmethod
    def slow_budget_seconds(config: pytest.Config) -> float | None:
        """Return the config-owned slow item budget, or None when unconfigured.

        Raises:
            UsageError: If FLEXT slow timeout policy; or if FLEXT slow timeout policy
                requires the pytest-timeout plugin.

        """
        raw_timeout = str(
            config.getini(
                _constants.FlextTestsConstantsValidator.ENFORCEMENT_SLOW_TIMEOUT_INI_OPTION
            )
        ).strip()
        if not raw_timeout:
            return None
        msg = (
            "FLEXT slow timeout policy: "
            f"{
                (
                    _constants.FlextTestsConstantsValidator
                ).ENFORCEMENT_SLOW_TIMEOUT_INI_OPTION
            } must "
            f"be a positive "
            "finite number"
        )
        try:
            slow_timeout = float(raw_timeout)
        except ValueError as err:
            raise pytest.UsageError(msg) from err
        if not math.isfinite(slow_timeout) or slow_timeout <= 0:
            raise pytest.UsageError(msg)
        if not any(
            config.pluginmanager.hasplugin(plugin_name)
            for plugin_name in ("timeout", "pytest_timeout")
        ):
            msg = "FLEXT slow timeout policy requires the pytest-timeout plugin"
            raise pytest.UsageError(msg)
        return slow_timeout

    @staticmethod
    def budget_markers() -> tuple[str, ...]:
        """Return every marker whose items run on the config-owned slow budget.

        Returns:
            The slow marker followed by the declared heavy-tier markers.

        """
        return (
            _constants.FlextTestsConstantsValidator.ENFORCEMENT_SLOW_MARKER,
            *_constants.FlextTestsConstantsValidator.ENFORCEMENT_HEAVY_TIER_MARKERS,
        )

    @classmethod
    def apply_slow_budget(
        cls,
        config: pytest.Config,
        items: list[pytest.Item],
    ) -> None:
        """Apply the shared slow budget independently of static enforcement.

        Raises:
            UsageError: If FLEXT slow timeout policy.

        """
        config.stash[cls.stash_slow_limit] = None
        slow_timeout = cls.slow_budget_seconds(config)
        config.stash[cls.stash_slow_limit] = slow_timeout
        markers = cls.budget_markers()
        for item in items if slow_timeout is not None else ():
            if item.stash.get(cls.stash_budgeted, False):
                continue
            if not any(item.get_closest_marker(marker) for marker in markers):
                continue
            if item.get_closest_marker("timeout") is not None:
                msg = (
                    "FLEXT slow timeout policy: explicit pytest.mark.timeout is "
                    f"forbidden; {item.nodeid} must use the config-owned slow budget"
                )
                raise pytest.UsageError(msg)
            item.stash[cls.stash_budgeted] = True
            if config.getoption("timeout") != 0:
                item.add_marker(pytest.mark.timeout(slow_timeout), append=False)

    @classmethod
    def record_duration(cls, report: pytest.TestReport) -> None:
        """Keep the native call-phase duration of one passed item and its slow mark.

        A timed-out item is already a failure, so only passed calls are kept.
        """
        config = cls.session_config
        if (
            config is None
            or report.when
            != _constants.FlextTestsConstantsValidator.ENFORCEMENT_CALL_PHASE
            or not report.passed
        ):
            return
        config.stash.setdefault(cls.stash_durations, {})[report.nodeid] = (
            report.duration,
            any(marker in report.keywords for marker in cls.budget_markers()),
        )

    @classmethod
    def timeout_limits(cls, config: pytest.Config) -> tuple[float, float]:
        """Ordinary and slow item budgets in force for this session.

        Returns:
            The ``(ordinary, slow)`` limits in seconds; zero means not set.

        """
        ordinary = float(
            config.getoption(
                _constants.FlextTestsConstantsValidator.ENFORCEMENT_TIMEOUT_OPTION, None
            )
            or 0
        )
        # An xdist controller never collects, so it resolves the budget here.
        slow = (
            config.stash[cls.stash_slow_limit]
            if cls.stash_slow_limit in config.stash
            else cls.slow_budget_seconds(config)
        ) or 0.0
        return ordinary, slow

    @classmethod
    def near_limit_items(cls, config: pytest.Config) -> list[tuple[float, bool, str]]:
        """Every passed item at or above the declared share of its own limit.

        Returns:
            One ``(share, marked_slow, line)`` per near item, highest first.

        """
        ratio = (
            _constants.FlextTestsConstantsValidator.ENFORCEMENT_SLOW_NEAR_LIMIT_RATIO
        )
        ordinary, slow = cls.timeout_limits(config)
        durations: dict[str, tuple[float, bool]] = (
            config.stash.get(cls.stash_durations, None) or {}
        )
        near: list[tuple[float, bool, str]] = []
        for nodeid, (duration, marked) in durations.items():
            limit = slow if marked else ordinary
            if limit > 0 and duration >= limit * ratio:
                kind = "slow" if marked else "ordinary"
                share = duration / limit
                line = f"  {share:.0%} of the {limit:.2f}s {kind} limit "
                near.append((share, marked, f"{line}({duration:.2f}s): {nodeid}"))
        return sorted(near, reverse=True)

    @classmethod
    def session_finish(cls, session: pytest.Session, exitstatus: int) -> None:
        """Fail a green suite that carries items near their timeout limit.

        A near-limit item is one loaded moment away from a timeout flake: the
        gate forces the item to be optimized or kept far from its limit.
        """
        if exitstatus != pytest.ExitCode.OK:
            return
        ordinary, _slow = cls.timeout_limits(session.config)
        # Without an ordinary budget no timer is applied at all, slow included:
        # comparing against the slow ini then would fail a green unbounded run.
        if not ordinary:
            return
        if cls.near_limit_items(session.config):
            session.exitstatus = pytest.ExitCode.TESTS_FAILED

    @classmethod
    def slow_report(
        cls,
        terminalreporter: pytest.TerminalReporter,
        config: pytest.Config,
    ) -> None:
        """Print every passed item near its ordinary or slow limit."""
        ordinary, _slow = cls.timeout_limits(config)
        near = cls.near_limit_items(config)
        terminalreporter.write_sep(
            "-",
            _constants.FlextTestsConstantsValidator.ENFORCEMENT_SLOW_REPORT_TITLE,
            yellow=True,
        )
        if not near:
            terminalreporter.write_line("no test near the ordinary or slow limit")
            return
        slow_count = sum(marked for _, marked, _ in near)
        ordinary_count = (
            f"{len(near) - slow_count} near the ordinary limit"
            if ordinary > 0
            else "ordinary limit not set, unmarked tests skipped"
        )
        terminalreporter.write_line(
            f"{ordinary_count}; {slow_count} near the slow limit",
        )
        terminalreporter.write_line(
            "near-limit is a gate: optimize the item or keep it far from its limit",
        )
        for _, _, line in near:
            terminalreporter.write_line(line)


__all__: list[str] = ["FlextTestsEnforcementDispatcher"]
