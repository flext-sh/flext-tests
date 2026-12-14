"""Behavioral coverage for the enforcement dispatcher public contract.

The end-to-end pytest11 pipeline (entry-point load ->
``pytest_warning_recorded`` -> ``pytest_terminal_summary``)
is driven inside a ``pytester`` subprocess sandbox and asserted on observable
outcomes plus the terminal summary the plugin promises to print. Subprocess
runs keep the real workspace untouched. Discovery contracts retain installed
plugin autoloading; dispatcher-only consumers load their declared owner alone.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys
from importlib import import_module
from importlib.metadata import distribution
from inspect import getattr_static
from pathlib import Path
from typing import TYPE_CHECKING

import flext_infra
import pytest
from flext_infra import config

import tests
from tests import c, t

if TYPE_CHECKING:
    from collections.abc import Mapping
    from importlib.metadata import EntryPoint


class TestsFlextTestsEnforcementPlugin:
    """Public contract of the enforcement dispatcher facade."""

    FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "enforcement"

    # Subprocess cases are reserved for contracts whose behavior is entry-point
    # discovery itself; ordinary dispatcher behavior stays in-process or loads
    # only its explicit owner plugins.

    @classmethod
    def _render(
        cls,
        destination: Path,
        template: str,
        values: Mapping[str, str] | None = None,
    ) -> Path:
        """Render one scenario template from the fleet fixture root.

        Returns:
            The written destination path.

        """
        rendered = tests.u.Cli.template_render(
            cls.FIXTURES / template,
            tests.m.Tests.TemplateContext(values=dict(values or {})),
        ).unwrap()
        destination.write_text(rendered, encoding="utf-8")
        return destination

    @classmethod
    def _write_pytest_ini(cls, pytester: t.Tests.Pytester, addopts: str = "") -> None:
        """Render the sandbox pytest configuration, with optional addopts."""
        cls._render(
            pytester.path / "pytest.ini",
            "pytest_ini.j2",
            {"addopts": addopts},
        )

    @staticmethod
    def _run_declared_plugins(
        pytester: t.Tests.Pytester,
        *args: str,
        autoload: bool,
    ) -> t.Tests.RunResult:
        """Run the sandbox with every declared plugin named, autoload on or off.

        Returns:
            The subprocess run result.

        """
        entries = TestsFlextTestsEnforcementPlugin._declared_pytest_entries()
        with tests.u.Tests.env_vars_context(
            {}
            if autoload
            else {"PYTEST_DISABLE_PLUGIN_AUTOLOAD": c.ParserBooleanToken.ONE},
            vars_to_clear=("PYTEST_ADDOPTS", "PYTEST_DISABLE_PLUGIN_AUTOLOAD"),
        ):
            return tests.u.Tests.pytest_subprocess(
                pytester,
                *(argument for entry in entries for argument in ("-p", entry.name)),
                *args,
            )

    @staticmethod
    def _declared_pytest_entries() -> tuple[EntryPoint, ...]:
        """Round-trip CUSTOM declarations through their installed distribution.

        Returns:
            tuple[EntryPoint, ...]: The installed pytest11 entry points.

        """
        root = Path(__file__).resolve().parents[2]
        metadata = tests.u.build_project_metadata(
            root, tests.u.read_project_document_cached(root)
        )
        document = tests.tm.ok(tests.u.Cli.toml_read_json(root / c.PYPROJECT_FILENAME))
        declared = tests.u.Cli.toml_mapping_path(
            document,
            ("project", "entry-points", "pytest11"),
        )
        if declared is None:
            pytest.fail("The project must declare its pytest11 plugin objects")
        entries = tuple(
            entry
            for entry in distribution(metadata.project.name).entry_points
            if entry.group == "pytest11"
        )
        tests.tm.that({entry.name: entry.value for entry in entries}, eq=declared)
        tests.tm.ok(bool(entries))
        return entries

    @staticmethod
    def test_flext_pytest11_entrypoints_have_one_package_owner() -> None:
        """Installed plugin identities and targets match their CUSTOM owner."""
        TestsFlextTestsEnforcementPlugin._declared_pytest_entries()

    @staticmethod
    def test_flext_pytest11_entrypoint_load_defers_fixture_imports(
        pytester: t.Tests.Pytester,
    ) -> None:
        """Cold entry-point discovery does not pre-import measured product code."""
        entries = TestsFlextTestsEnforcementPlugin._declared_pytest_entries()
        selected = tuple((entry.name, entry.value) for entry in entries)
        probe = (
            "from importlib.metadata import entry_points\n"
            "from pathlib import Path\n"
            "import sys\n"
            "import pytest\n"
            "from flext_core.lazy import lazy\n"
            "entries = {entry.name: entry for entry "
            "in entry_points(group='pytest11')}\n"
            "manager = pytest.PytestPluginManager()\n"
            f"for name, target in {selected!r}:\n"
            "    if entries[name].value != target:\n"
            "        raise RuntimeError(f'entry target drift: {name}')\n"
            "    manager.register(entries[name].load(), name=name)\n"
            "packages = "
            "{'flext_tests._fixtures', 'flext_tests._fixtures._enforcement'}\n"
            "eager = sorted(name for name in sys.modules "
            "if name.startswith('flext_tests._fixtures') and name not in packages)\n"
            "if eager or lazy.module_cache:\n"
            "    raise RuntimeError(f'eager fixtures: {eager}, {lazy.module_cache}')\n"
            "from flext_tests._fixtures import _enforcement\n"
            "dispatcher = _enforcement.FlextTestsEnforcementDispatcher\n"
            "if set(lazy.module_cache) != {dispatcher.__module__}:\n"
            "    raise RuntimeError(f'eager dispatcher owners: {lazy.module_cache}')\n"
            "if dispatcher.declares_internal_flext(Path.cwd()):\n"
            "    raise RuntimeError('ungoverned fixture became a FLEXT project')\n"
            "expected = {'flext_tests._constants.validator', dispatcher.__module__}\n"
            "if set(lazy.module_cache) != expected or any(\n"
            "    owner is not sys.modules[name]\n"
            "    for name, owner in lazy.module_cache.items()\n"
            "):\n"
            "    raise RuntimeError(f'unexpected owners: {lazy.module_cache}')\n"
        )
        completed = pytester.runpython_c(probe)
        tests.tm.that(completed.ret, eq=0)
        tests.tm.that(completed.errlines, eq=[])

    @staticmethod
    def test_fixture_entrypoint_registers_the_class_object(
        pytestconfig: t.Tests.Config,
    ) -> None:
        """Installed metadata registers static hooks, not a module or factory."""
        for entry in TestsFlextTestsEnforcementPlugin._declared_pytest_entries():
            plugin = entry.load()
            tests.tm.ok(isinstance(plugin, type))
            tests.tm.ok(callable(plugin))
            tests.tm.that(f"{plugin.__module__}:{plugin.__qualname__}", eq=entry.value)
            hook_name = "pytest_collection_modifyitems"
            tests.tm.that(
                isinstance(getattr_static(plugin, hook_name), staticmethod),
                eq=True,
            )
            tests.tm.that(
                [
                    name
                    for name, value in vars(import_module(entry.module)).items()
                    if name.startswith("pytest_") and callable(value)
                ],
                eq=[],
            )
            tests.tm.that(
                pytestconfig.pluginmanager.get_plugin(entry.name) is plugin, eq=True
            )
            implementations = [
                hook
                for hook in getattr(pytestconfig.hook, hook_name).get_hookimpls()
                if hook.plugin is plugin
            ]
            tests.tm.that(
                [hook.function for hook in implementations],
                eq=[plugin.pytest_collection_modifyitems],
            )

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize("autoload", [False, True])
    def test_fixture_entrypoint_supports_explicit_loading_and_autoload(
        pytester: t.Tests.Pytester,
        *,
        autoload: bool,
    ) -> None:
        """Named loading preserves pre-parse options, fixtures and registry identity."""
        entries = TestsFlextTestsEnforcementPlugin._declared_pytest_entries()
        selected = tuple((entry.name, entry.value) for entry in entries)
        TestsFlextTestsEnforcementPlugin._write_pytest_ini(pytester)
        TestsFlextTestsEnforcementPlugin._render(
            pytester.path / "test_plugin.py",
            "plugin_consumer.py.j2",
            {"selected": repr(selected)},
        )
        result = TestsFlextTestsEnforcementPlugin._run_declared_plugins(
            pytester,
            "--no-flext-enforce",
            "--flext-enforce-strict",
            "--flext-enforce-rules=probe",
            autoload=autoload,
        )
        result.assert_outcomes(passed=1)
        tests.tm.that(result.ret, eq=flext_infra.FlextInfraTestRunner.nodes.ExitCode.OK)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize("autoload", [False, True])
    def test_class_fixture_plugins_preserve_shared_lifecycle(
        pytester: t.Tests.Pytester,
        *,
        autoload: bool,
    ) -> None:
        """Cold consumers share sessions, reset every item and close on failure.

        Settings roots keep one published identity and reload their sources in
        place per item; the DI container is rebuilt per item.
        """
        TestsFlextTestsEnforcementPlugin._write_pytest_ini(pytester)
        TestsFlextTestsEnforcementPlugin._render(
            pytester.path / "test_lifecycle.py",
            "lifecycle_consumer.py.j2",
        )
        result = TestsFlextTestsEnforcementPlugin._run_declared_plugins(
            pytester,
            "-p",
            "no:randomly",
            "--no-flext-enforce",
            autoload=autoload,
        )
        result.assert_outcomes(passed=3, failed=1)
        tests.tm.that(
            result.ret, eq=flext_infra.FlextInfraTestRunner.nodes.ExitCode.TESTS_FAILED
        )
        records = sorted(pytester.path.glob("runtime-*"))
        tests.tm.that(len(records), eq=4)
        directories = {record.read_text() for record in records}
        tests.tm.that(len(directories), eq=1)
        for directory in directories:
            tests.tm.fail(Path(directory).exists())

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_inactive_session_collects_only_consumer_tests(
        pytester: t.Tests.Pytester,
    ) -> None:
        """Shared fixtures register without activating enforcement in a sandbox."""
        TestsFlextTestsEnforcementPlugin._write_pytest_ini(pytester)
        TestsFlextTestsEnforcementPlugin._render(
            pytester.path / "test_probe.py",
            "probe_collection.py.j2",
        )
        result = tests.u.Tests.pytest_subprocess(pytester, "--collect-only")
        tests.tm.that(result.ret, eq=flext_infra.FlextInfraTestRunner.nodes.ExitCode.OK)
        result.stdout.fnmatch_lines(["*collected 1 item*", "*test_probe*"])
        result.stdout.no_fnmatch_line("*flext-enforce*")

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_inactive_enforcement_session_never_imports_flext_infra(
        pytester: t.Tests.Pytester,
    ) -> None:
        """The enforcement plugin alone keeps an ungoverned session off flext-infra.

        Mirrors the nested run of flext-infra's collection-manifest contract
        with only the flext-tests enforcement plugin loaded: flext-infra is
        reached through its CLI and its own pytest plugin, so an ungoverned
        enforcement session imports no ``flext_infra`` module at all.
        """
        TestsFlextTestsEnforcementPlugin._write_pytest_ini(pytester)
        TestsFlextTestsEnforcementPlugin._render(
            pytester.path / "conftest.py",
            "probe_imports_conftest.py.j2",
        )
        pytester.makepyfile(test_probe="def test_probe() -> None:\n    assert True\n")
        entries = TestsFlextTestsEnforcementPlugin._declared_pytest_entries()
        enforcement = next(
            entry
            for entry in entries
            if entry.name == config.Infra.tooling.tools.pytest.enforcement_plugin
        )
        with tests.u.Tests.env_vars_context(
            {"PYTEST_DISABLE_PLUGIN_AUTOLOAD": c.ParserBooleanToken.ONE},
            vars_to_clear=("PYTEST_ADDOPTS",),
        ):
            result = tests.u.Tests.pytest_subprocess(
                pytester,
                "-p",
                enforcement.name,
                "--collect-only",
                "-q",
            )
        tests.tm.that(result.ret, eq=flext_infra.FlextInfraTestRunner.nodes.ExitCode.OK)
        result.stdout.fnmatch_lines(["*test_probe*"])

    # ---- end-to-end pytest11 pipeline via pytester subprocess ----------------

    @classmethod
    def _write_violation_module(cls, pytester: t.Tests.Pytester) -> None:
        """Write a warning consumer with only its installed dispatcher selected."""
        cls._write_pytest_ini(
            pytester,
            "--disable-plugin-autoload -p "
            f"{config.Infra.tooling.tools.pytest.enforcement_plugin}",
        )
        cls._render(
            pytester.path / "test_violation.py",
            "warning_consumer.py.j2",
            {"category": tests.e.MroViolationError.__name__},
        )

    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_dispatcher_inactive_outside_workspace(
        self,
        pytester: t.Tests.Pytester,
    ) -> None:
        """Without workspace markers the dispatcher stays silent and passive."""
        self._write_violation_module(pytester)
        result = tests.u.Tests.pytest_subprocess(pytester)
        result.assert_outcomes(passed=1, warnings=1)
        result.stdout.no_fnmatch_line("*flext-enforce*")
        result.stdout.no_fnmatch_line("runtime warnings captured:*")

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_infra_rule_engine_boundary_returns_results(tmp_path: Path) -> None:
        """Engine findings come through the public Result boundary.

        A rule the engine does not declare is a failure, never an empty scan.
        """
        project = tmp_path / "flext-contract-probe"
        package = project / "src" / "flext_contract_probe"
        package.mkdir(parents=True)
        (package / "__init__.py").write_text(
            '"""Probe."""\n\nfrom __future__ import annotations\n',
            encoding="utf-8",
        )
        (project / "pyproject.toml").write_text(
            '[project]\nname = "flext-contract-probe"\nversion = "0.1.0"\n'
            "dependencies = []\n",
            encoding="utf-8",
        )
        flext_infra.u.Infra.git_init(
            flext_infra.m.Infra.GitRepoRequest(repo_root=project),
        ).unwrap()
        (project / ".venv").symlink_to(Path(sys.prefix), target_is_directory=True)
        missing = tests.u.Tests.infra_rule_findings(
            project, required_rule_ids=frozenset({"no-such-rule"})
        )
        tests.tm.fail(missing, has="no-such-rule")
        tests.tm.ok(
            tests.u.Tests.infra_rule_findings(project, required_rule_ids=frozenset())
        )
