"""Behavioral contracts for config-owned slow pytest item budgets.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os

import flext_infra
from flext_infra import config

import tests
from tests import c, t


class TestsFlextTestsSlowTimeoutPolicy:
    """Exercise the installed enforcement adapter through nested pytest runs."""

    slow_timeout_seconds = 0.75
    report_slow_timeout_seconds = 3.0
    report_ordinary_timeout_seconds = 2.0

    @staticmethod
    def _make_ini(
        pytester: t.Tests.Pytester,
        *,
        slow_timeout: str | None,
        markers: tuple[str, ...] = ("slow: explicitly slow contract",),
    ) -> None:
        """Write one isolated policy using arbitrary non-production budgets."""
        lines = ["[pytest]", "markers ="]
        lines.extend(f"    {marker}" for marker in markers)
        if slow_timeout is not None:
            lines.append(f"flext_slow_timeout_seconds = {slow_timeout}")
        pytester.makeini("\n".join(lines))

    @staticmethod
    def _run_pytest(
        pytester: t.Tests.Pytester,
        *,
        include_timeout_plugin: bool = True,
        unbounded: bool = False,
        ordinary_timeout: float | None = None,
    ) -> t.Tests.RunResult:
        """Run only the two owner plugins in a subprocess-isolated session.

        Returns:
            The resulting ``pytest.RunResult``.

        """
        variable = "PYTEST_DISABLE_PLUGIN_AUTOLOAD"
        previous = os.environ.get(variable)
        os.environ[variable] = c.ParserBooleanToken.ONE
        enforcement = config.Infra.tooling.tools.pytest.enforcement_plugin
        plugins = (
            ("-p", "pytest_timeout", "-p", enforcement)
            if include_timeout_plugin
            else ("-p", enforcement)
        )
        try:
            return tests.u.Tests.pytest_subprocess(
                pytester,
                *plugins,
                *(("--timeout=0",) if unbounded else ()),
                *(
                    (f"--timeout={ordinary_timeout}",)
                    if ordinary_timeout is not None
                    else ()
                ),
            )
        finally:
            if previous is None:
                os.environ.pop(variable, None)
            else:
                os.environ[variable] = previous

    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_configured_budget_applies_only_to_explicit_slow_items(
        self,
        pytester: t.Tests.Pytester,
    ) -> None:
        """Only slow items receive a timer; regular items have no item budget."""
        self._make_ini(pytester, slow_timeout=str(self.slow_timeout_seconds))
        pytester.makepyfile(
            "import pytest\n"
            "\n"
            "from flext_tests import tm\n"
            "\n"
            "\n"
            "@pytest.mark.slow\n"
            "def test_slow_budget(request: pytest.FixtureRequest) -> None:\n"
            "    marker = request.node.get_closest_marker('timeout')\n"
            "    tm.ok(marker is not None)\n"
            "    if marker is not None:\n"
            f"        tm.that(marker.args, eq=({self.slow_timeout_seconds},))\n"
            "\n"
            "\n"
            "def test_regular_budget(request: pytest.FixtureRequest) -> None:\n"
            "    tm.that(request.node.get_closest_marker('timeout'), none=True)\n",
        )

        result = self._run_pytest(pytester)

        result.assert_outcomes(passed=2)
        tests.tm.that(
            result.ret,
            eq=flext_infra.FlextInfraTestRunner.nodes.ExitCode.OK,
        )
        result.stdout.fnmatch_lines([
            "*flext slow tests*",
            "no test near the ordinary or slow limit",
        ])

    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_heavy_tier_items_share_the_slow_budget(
        self,
        pytester: t.Tests.Pytester,
    ) -> None:
        """A heavy tier or capability receives the slow budget; a unit item does not."""
        self._make_ini(
            pytester,
            slow_timeout=str(self.slow_timeout_seconds),
            markers=(
                "slow: explicitly slow contract",
                "integration: heavy tier contract",
                "docker: heavy capability contract",
                "unit: ordinary contract",
            ),
        )
        pytester.makepyfile(
            "import pytest\n"
            "\n"
            "from flext_tests import tm\n"
            "\n"
            "\n"
            "@pytest.mark.integration\n"
            "def test_integration_budget(request: pytest.FixtureRequest) -> None:\n"
            "    marker = request.node.get_closest_marker('timeout')\n"
            "    tm.ok(marker is not None)\n"
            "    if marker is not None:\n"
            f"        tm.that(marker.args, eq=({self.slow_timeout_seconds},))\n"
            "\n"
            "\n"
            "@pytest.mark.docker\n"
            "def test_docker_budget(request: pytest.FixtureRequest) -> None:\n"
            "    marker = request.node.get_closest_marker('timeout')\n"
            "    tm.ok(marker is not None)\n"
            "    if marker is not None:\n"
            f"        tm.that(marker.args, eq=({self.slow_timeout_seconds},))\n"
            "\n"
            "\n"
            "@pytest.mark.unit\n"
            "def test_unit_budget(request: pytest.FixtureRequest) -> None:\n"
            "    tm.that(request.node.get_closest_marker('timeout'), none=True)\n",
        )

        result = self._run_pytest(pytester)

        result.assert_outcomes(passed=3)

    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_unbounded_run_disables_regular_and_slow_item_timers(
        self,
        pytester: t.Tests.Pytester,
    ) -> None:
        """The full-run override disables timers without changing owned budgets."""
        self._make_ini(pytester, slow_timeout=str(self.slow_timeout_seconds))
        pytester.makepyfile(
            "import pytest\n"
            "from flext_tests import tm\n"
            "\n"
            "def test_unbounded(request: pytest.FixtureRequest) -> None:\n"
            "    tm.that(request.config.getoption('timeout'), eq=0)\n"
            "    tm.that(request.node.get_closest_marker('timeout'), none=True)\n"
            "\n"
            "@pytest.mark.slow\n"
            "def test_slow_unbounded(request: pytest.FixtureRequest) -> None:\n"
            "    tm.that(request.config.getoption('timeout'), eq=0)\n"
            "    tm.that(request.node.get_closest_marker('timeout'), none=True)\n",
        )

        self._run_pytest(pytester, unbounded=True).assert_outcomes(passed=2)

    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_absent_slow_budget_requires_no_timeout_plugin(
        self,
        pytester: t.Tests.Pytester,
    ) -> None:
        """An unconfigured project needs no timer for slow or regular items."""
        self._make_ini(pytester, slow_timeout=None)
        pytester.makepyfile(
            "import pytest\n"
            "\n"
            "from flext_tests import tm\n"
            "\n"
            "\n"
            "@pytest.mark.slow\n"
            "def test_slow_without_budget(request: pytest.FixtureRequest) -> None:\n"
            "    tm.that(request.node.get_closest_marker('timeout'), none=True)\n"
            "\n"
            "\n"
            "def test_regular_without_budget(request: pytest.FixtureRequest) -> None:\n"
            "    tm.that(request.node.get_closest_marker('timeout'), none=True)\n",
        )

        self._run_pytest(pytester, include_timeout_plugin=False).assert_outcomes(
            passed=2
        )

    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "invalid_timeout", [c.ParserBooleanToken.ZERO, "nan", "not-a-number"]
    )
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize("unbounded", [False, True])
    def test_invalid_slow_budget_fails_closed(
        self,
        pytester: t.Tests.Pytester,
        invalid_timeout: str,
        *,
        unbounded: bool,
    ) -> None:
        """Non-positive, non-finite, and malformed policy values are rejected."""
        self._make_ini(pytester, slow_timeout=invalid_timeout)
        pytester.makepyfile("def test_policy_probe() -> None:\n    pass\n")

        result = self._run_pytest(pytester, unbounded=unbounded)

        tests.tm.that(result.ret, ne=flext_infra.FlextInfraTestRunner.nodes.ExitCode.OK)
        result.stderr.fnmatch_lines([
            "*FLEXT slow timeout policy:*must be a positive finite number*",
        ])

    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize("unbounded", [False, True])
    def test_explicit_slow_timeout_marker_fails_closed(
        self,
        pytester: t.Tests.Pytester,
        *,
        unbounded: bool,
    ) -> None:
        """Slow test code cannot restate or weaken its config-owned budget."""
        self._make_ini(pytester, slow_timeout=str(self.slow_timeout_seconds))
        pytester.makepyfile(
            "import pytest\n"
            "\n"
            "\n"
            "@pytest.mark.slow\n"
            f"@pytest.mark.timeout({self.slow_timeout_seconds})\n"
            "def test_explicit_timeout() -> None:\n"
            "    pass\n",
        )

        result = self._run_pytest(pytester, unbounded=unbounded)

        tests.tm.that(result.ret, ne=flext_infra.FlextInfraTestRunner.nodes.ExitCode.OK)
        result.stderr.fnmatch_lines([
            "*FLEXT slow timeout policy:*explicit pytest.mark.timeout is forbidden*",
        ])

    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_configured_policy_requires_pytest_timeout(
        self,
        pytester: t.Tests.Pytester,
    ) -> None:
        """Configured slow budgets fail if the timer owner is not loaded."""
        self._make_ini(pytester, slow_timeout=str(self.slow_timeout_seconds))
        pytester.makepyfile("def test_policy_probe() -> None:\n    pass\n")

        result = self._run_pytest(pytester, include_timeout_plugin=False)

        tests.tm.that(result.ret, ne=flext_infra.FlextInfraTestRunner.nodes.ExitCode.OK)
        result.stderr.fnmatch_lines([
            "*FLEXT slow timeout policy requires the pytest-timeout plugin*",
        ])

    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_unbounded_run_keeps_a_green_slow_item_near_the_budget_ok(
        self,
        pytester: t.Tests.Pytester,
    ) -> None:
        """An unbounded run applies no timer, so near-limit never fails it."""
        self._make_ini(pytester, slow_timeout="0.75")
        pytester.makepyfile(
            "import time\n"
            "\n"
            "import pytest\n"
            "\n"
            "\n"
            "@pytest.mark.slow\n"
            "def test_slow_near_limit() -> None:\n"
            "    time.sleep(0.65)\n",
        )

        result = self._run_pytest(pytester, unbounded=True)

        result.assert_outcomes(passed=1)
        tests.tm.that(
            result.ret,
            eq=flext_infra.FlextInfraTestRunner.nodes.ExitCode.OK,
        )

    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_report_lists_passed_items_near_their_limit_by_share(
        self,
        pytester: t.Tests.Pytester,
    ) -> None:
        """Near-limit regular and slow items are listed; fast and far ones are not."""
        self._make_ini(pytester, slow_timeout=str(self.report_slow_timeout_seconds))
        pytester.makepyfile(
            "import time\n"
            "\n"
            "import pytest\n"
            "\n"
            "\n"
            "def test_regular_near_limit() -> None:\n"
            "    time.sleep(1.7)\n"
            "\n"
            "\n"
            "@pytest.mark.slow\n"
            "def test_slow_near_limit() -> None:\n"
            "    time.sleep(2.5)\n"
            "\n"
            "\n"
            "@pytest.mark.slow\n"
            "def test_slow_far_from_limit() -> None:\n"
            "    time.sleep(0.1)\n"
            "\n"
            "\n"
            "def test_fast() -> None:\n"
            "    pass\n",
        )

        result = self._run_pytest(
            pytester, ordinary_timeout=self.report_ordinary_timeout_seconds
        )

        result.assert_outcomes(passed=4)
        tests.tm.that(
            result.ret,
            eq=flext_infra.FlextInfraTestRunner.nodes.ExitCode.TESTS_FAILED,
        )
        result.stdout.fnmatch_lines([
            "*flext slow tests*",
            "1 near the ordinary limit; 1 near the slow limit",
            "near-limit is a gate: optimize the item or keep it far from its limit",
        ])
        result.stdout.fnmatch_lines_random([
            "*% of the 3.00s slow limit (*s): *::test_slow_near_limit",
            "*% of the 2.00s ordinary limit (*s): *::test_regular_near_limit",
        ])
        result.stdout.no_fnmatch_line("*limit (*::test_fast")
        result.stdout.no_fnmatch_line("*limit (*::test_slow_far_from_limit")
