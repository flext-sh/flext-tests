"""Testmon selects each test whose config input changed since its last run.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from pathlib import Path

import pytest
from flext_infra import c

from tests import t, tm, u


class TestsFlextTestsCollectionConfigDependencies:
    """A second run keeps every consumer of a changed config value."""

    @staticmethod
    def _project(pytester: t.Tests.Pytester, files: t.StrMapping) -> Path:
        """Write one package with its tests and return its source directory.

        Returns:
            The package directory under ``src``.

        """
        package = pytester.path / c.Infra.DEFAULT_SRC_DIR / "receipt_sample"
        pytester.makepyprojecttoml(
            '[project]\nname = "receipt-sample"\nversion = "0.1.0"\n'
            f'dependencies = ["{c.Infra.PKG_CORE}"]\n'
            '[tool.pytest.ini_options]\npythonpath = ["src"]\n'
        )
        for relative, text in {c.Infra.INIT_PY: "", **files}.items():
            target = package / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding=c.DEFAULT_ENCODING)
        return package

    @staticmethod
    def _run(pytester: t.Tests.Pytester) -> t.Tests.RunResult:
        """Run the sample with Testmon selection and config receipts.

        Returns:
            The native pytest result.

        """
        arguments = [
            "-v",
            "-p",
            "testmon.pytest_testmon",
            "--testmon",
            f"{c.Infra.PYTEST_CONFIG_RECEIPTS_OPTION}={pytester.path / 'receipts'}",
        ]
        with u.Tests.env_vars_context(
            {"PYTEST_DISABLE_PLUGIN_AUTOLOAD": c.ParserBooleanToken.ONE},
            # The outer run's database would answer for the sample's tests.
            vars_to_clear=("PYTEST_ADDOPTS", c.Infra.PYTEST_ENV_TESTMON_DATAFILE),
        ):
            return pytester.runpython_c(
                "import sys\n"
                "import pytest\n"
                "from flext_tests import FlextTestsCollectionPlugin\n"
                f"sys.exit(pytest.main({arguments!r},"
                " plugins=[FlextTestsCollectionPlugin]))\n"
            )

    @pytest.mark.slow
    @pytest.mark.parametrize(
        ("source", "before", "after"),
        [
            ("rules/limits.yaml", "alpha: 7\n", "alpha: 8\n"),
            ("limits.toml", "alpha = 7\n", "alpha = 8\n"),
            ("limits.yml", "alpha: 7\n", "alpha: 8\n"),
            ("limits.pyi", "alpha: int\n", "alpha: str\n"),
            ("limits.json", '{"alpha": 7}\n', '{"alpha": 8}\n'),
        ],
        ids=["nested-directory", "toml", "yml", "pyi", "json"],
    )
    def test_an_edited_config_file_selects_the_test_that_opened_it(
        self,
        pytester: t.Tests.Pytester,
        source: str,
        before: str,
        after: str,
    ) -> None:
        """Any file of the config tree is a dependency of the test that opens it."""
        package = self._project(pytester, {f"{c.CONFIG_DIR_NAME}/{source}": before})
        opened = (package / c.CONFIG_DIR_NAME / source).relative_to(pytester.path)
        pytester.makepyfile(
            test_sample=(
                "from pathlib import Path\n\n"
                "def test_reads_the_source() -> None:\n"
                f"    assert Path({opened.as_posix()!r}).read_bytes()\n\n"
                "def test_reads_nothing() -> None:\n    assert True\n"
            )
        )
        self._run(pytester).assert_outcomes(passed=2)

        (package / c.CONFIG_DIR_NAME / source).write_text(
            after, encoding=c.DEFAULT_ENCODING
        )
        result = self._run(pytester)

        tm.that(result.ret, eq=pytest.ExitCode.OK)
        result.assert_outcomes(passed=1, deselected=1)
        result.stdout.fnmatch_lines(["*test_reads_the_source PASSED*"])

    @pytest.mark.slow
    @pytest.mark.parametrize(
        ("threshold", "fixture"),
        [
            (
                (
                    "import functools\n\n"
                    "from receipt_sample import config\n\n"
                    "@functools.cache\n"
                    "def alpha() -> int:\n    return config.alpha\n"
                ),
                (
                    "from receipt_sample.threshold import alpha as kept\n\n"
                    "@pytest.fixture\n"
                    "def alpha() -> int:\n    return kept()\n"
                ),
            ),
            (
                (
                    "import functools\n\n"
                    "from receipt_sample import config\n\n"
                    "class Threshold:\n"
                    "    @functools.cached_property\n"
                    "    def alpha(self) -> int:\n        return config.alpha\n\n"
                    "shared = Threshold()\n"
                ),
                (
                    "from receipt_sample.threshold import shared\n\n"
                    "@pytest.fixture\n"
                    "def alpha() -> int:\n    return shared.alpha\n"
                ),
            ),
            (
                "",
                (
                    "from receipt_sample import config\n\n"
                    "@pytest.fixture(scope='session')\n"
                    "def alpha() -> int:\n    return config.alpha\n"
                ),
            ),
            (
                (
                    "import functools\n\n"
                    "from receipt_sample import config\n\n"
                    "@functools.lru_cache\n"
                    "def alpha() -> int:\n    return config.alpha\n"
                ),
                (
                    "from receipt_sample.threshold import alpha as kept\n\n"
                    "@pytest.fixture\n"
                    "def alpha() -> int:\n    return kept()\n"
                ),
            ),
            (
                (
                    "import functools\nfrom pathlib import Path\n\n"
                    "class Threshold:\n"
                    "    @staticmethod\n"
                    "    @functools.cache\n"
                    "    def read(name: str) -> str:\n"
                    f"        folder = Path(__file__).parent / '{c.CONFIG_DIR_NAME}'\n"
                    "        return (folder / name).read_text(encoding='utf-8')\n\n"
                    "    warm = read('other.txt')\n"
                ),
                (
                    "from receipt_sample.threshold import Threshold\n\n"
                    "@pytest.fixture\n"
                    "def alpha() -> str:\n    return Threshold.read('sample.yaml')\n"
                ),
            ),
        ],
        ids=[
            "cache",
            "cached-property",
            "session-fixture",
            "lru-cache",
            "first-call-in-the-class-body",
        ],
    )
    def test_a_kept_read_selects_every_test_that_used_the_value(
        self, pytester: t.Tests.Pytester, threshold: str, fixture: str
    ) -> None:
        """A value read once and kept is a dependency of its later users."""
        package = self._project(
            pytester,
            {
                f"{c.CONFIG_DIR_NAME}/sample.yaml": "alpha: 7\n",
                f"{c.CONFIG_DIR_NAME}/other.txt": "text\n",
                c.Infra.INIT_PY: "from receipt_sample.owner import config\n",
                "owner.py": (
                    "from flext_core import FlextConfig\n\n"
                    "class Root(FlextConfig):\n    alpha: int\n\n"
                    "config = Root.fetch_global()\n"
                ),
                "threshold.py": threshold,
            },
        )
        pytester.makepyfile(
            test_sample=(
                f"import pytest\n{fixture}\n"
                "def test_first(alpha: int) -> None:\n    assert alpha\n\n"
                "def test_second(alpha: int) -> None:\n    assert alpha\n"
            )
        )
        self._run(pytester).assert_outcomes(passed=2)

        (package / c.CONFIG_DIR_NAME / "sample.yaml").write_text(
            "alpha: 8\n", encoding=c.DEFAULT_ENCODING
        )
        result = self._run(pytester)

        tm.that(result.ret, eq=pytest.ExitCode.OK)
        # A run without the first run's database would select both for no edit.
        result.stdout.no_fnmatch_line("*testmon: new DB*")
        result.assert_outcomes(passed=2)

    @pytest.mark.slow
    def test_a_child_of_a_session_fixture_marks_only_its_first_test(
        self, pytester: t.Tests.Pytester
    ) -> None:
        """One child process does not make every later test depend on all config."""
        package = self._project(
            pytester, {f"{c.CONFIG_DIR_NAME}/sample.yaml": "alpha: 7\n"}
        )
        pytester.makepyfile(
            test_sample=(
                "import subprocess\nimport sys\n\nimport pytest\n\n"
                "@pytest.fixture(scope='session')\n"
                "def started() -> None:\n"
                "    subprocess.run([sys.executable, '-c', ''], check=True)\n\n"
                "def test_starts_the_child(started: None) -> None:\n"
                "    assert True\n\n"
                "def test_uses_nothing() -> None:\n    assert True\n"
            )
        )
        self._run(pytester).assert_outcomes(passed=2)

        (package / c.CONFIG_DIR_NAME / "sample.yaml").write_text(
            "alpha: 8\n", encoding=c.DEFAULT_ENCODING
        )
        result = self._run(pytester)

        tm.that(result.ret, eq=pytest.ExitCode.OK)
        result.assert_outcomes(passed=1, deselected=1)
        result.stdout.fnmatch_lines(["*test_starts_the_child PASSED*"])

    @pytest.mark.slow
    def test_a_config_file_without_a_suffix_does_not_break_the_run(
        self, pytester: t.Tests.Pytester
    ) -> None:
        """Testmon cannot fingerprint such a file, so it is not a dependency."""
        package = self._project(pytester, {f"{c.CONFIG_DIR_NAME}/NOTICE": "text\n"})
        opened = (package / c.CONFIG_DIR_NAME / "NOTICE").relative_to(pytester.path)
        pytester.makepyfile(
            test_sample=(
                "from pathlib import Path\n\n"
                "def test_reads_the_notice() -> None:\n"
                f"    assert Path({opened.as_posix()!r}).read_bytes()\n"
            )
        )

        result = self._run(pytester)

        tm.that(result.ret, eq=pytest.ExitCode.OK)
        result.assert_outcomes(passed=1)

        (package / c.CONFIG_DIR_NAME / "NOTICE").write_text(
            "changed\n", encoding=c.DEFAULT_ENCODING
        )
        # Testmon drops the whole unchanged module before it collects its test.
        self._run(pytester).stdout.fnmatch_lines(["*no tests ran*"])
