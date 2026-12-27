"""Temporary directory of one test run: in memory, private and removed.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import flext_infra

import tests
from tests import c, u

if TYPE_CHECKING:
    from tests import t


class TestsFlextTestsTemporaryDirectory:
    """Public contract of the run-owned temporary directory."""

    @flext_infra.FlextInfraTestRunner.nodes.fixture
    @staticmethod
    def host(monkeypatch: t.Tests.MonkeyPatch, tmp_path: Path) -> tuple[Path, Path]:
        """Declare one host with its own runtime and temporary directories.

        Returns:
            The package's runtime directory and the host's temporary one.

        """
        runtime, temporary = tmp_path / "runtime", tmp_path / "host"
        for directory in (runtime, temporary):
            directory.mkdir()
        for variable in (c.Tests.SHARED_ROOT_VARIABLE, "FLEXT_TESTS_RUNTIME_DIR"):
            monkeypatch.delenv(variable, raising=False)
        monkeypatch.setenv("XDG_RUNTIME_DIR", str(runtime))
        monkeypatch.setenv("TMPDIR", str(temporary))
        return tests.FlextTestsSettings.resolve_runtime_dir(), temporary

    @staticmethod
    def _run(
        pytester: t.Tests.Pytester, *args: str, ending: str = "pass"
    ) -> tuple[t.Tests.RunResult, dict[str, str]]:
        """Run one real pytest over a test that records its directories.

        Returns:
            The finished run and the directories that its test saw, by name.

        """
        seen = pytester.path / "seen.json"
        pytester.makepyfile(
            test_probe=(
                "import json, os, pathlib, signal, tempfile\n\n"
                "from flext_tests import u\n\n\n"
                "def test_probe(tmp_path, scratch_root):\n"
                "    (tmp_path / 'left').write_text('x')\n"
                "    seen = {\n"
                "        'tmp_path': str(tmp_path),\n"
                "        'tempfile': tempfile.gettempdir(),\n"
                "        'scratch': str(scratch_root),\n"
                "        'docker': str(u.Tests.docker_state_dir()),\n"
                "    }\n"
                f"    pathlib.Path({str(seen)!r}).write_text(json.dumps(seen))\n"
                f"    {ending}\n"
            ),
        )
        result = pytester.run(
            sys.executable,
            "-m",
            "pytest",
            "-p",
            "no:cacheprovider",
            "-p",
            "no:flext_tests_enforcement",
            *args,
        )
        return result, json.loads(seen.read_text(encoding="utf-8"))

    @classmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("ending", "args", "outcome"),
        [
            ("pass", (), {"passed": 1}),
            ("assert False", (), {"failed": 1}),
            ("pass", ("-n", "1"), {"passed": 1}),
        ],
        ids=["passed", "failed", "worker"],
    )
    def test_a_run_owns_its_directory_and_leaves_nothing(
        cls,
        pytester: t.Tests.Pytester,
        host: tuple[Path, Path],
        *,
        ending: str,
        args: tuple[str, ...],
        outcome: dict[str, int],
    ) -> None:
        """Private files sit in the runtime directory, shared state on the host."""
        runtime, temporary = host

        result, seen = cls._run(pytester, *args, ending=ending)

        result.assert_outcomes(**outcome)
        for private in ("tmp_path", "tempfile"):
            tests.tm.that(Path(seen[private]).is_relative_to(runtime), eq=True)
        tests.tm.that(seen["scratch"], eq=str(temporary / "flext" / "scratch"))
        tests.tm.that(seen["docker"], eq=str(temporary / "flext" / "docker"))
        tests.tm.that([path.name for path in runtime.iterdir()], eq=["runs.lock"])
        tests.tm.that([path.name for path in temporary.iterdir()], eq=["flext"])

    @classmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_the_next_run_removes_only_what_a_killed_run_left(
        cls,
        pytester: t.Tests.Pytester,
        host: tuple[Path, Path],
    ) -> None:
        """A directory outlives its run only while a process holds its lock."""
        runtime, _temporary = host
        live = runtime / "pytest-live"

        _, killed = cls._run(pytester, ending="os.kill(os.getpid(), signal.SIGKILL)")
        tests.tm.that(Path(killed["tmp_path"]).is_dir(), eq=True)
        with u.Tests.FileLock(live / c.Tests.RUN_OWNER_LOCK):
            result, _ = cls._run(pytester)

        result.assert_outcomes(passed=1)
        tests.tm.that(
            sorted(path.name for path in runtime.iterdir()),
            eq=["pytest-live", "runs.lock"],
        )

    @classmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.slow
    def test_an_explicit_directory_belongs_to_its_caller(
        cls,
        pytester: t.Tests.Pytester,
        host: tuple[Path, Path],
        tmp_path: Path,
    ) -> None:
        """The named directory is used and kept; the rest stays private."""
        runtime, _temporary = host
        chosen = tmp_path / "chosen"

        result, seen = cls._run(pytester, f"--basetemp={chosen}")

        result.assert_outcomes(passed=1)
        tests.tm.that(Path(seen["tmp_path"]).is_relative_to(chosen), eq=True)
        tests.tm.that(Path(seen["tempfile"]).is_relative_to(runtime), eq=True)
        tests.tm.that(chosen.is_dir(), eq=True)


__all__: list[str] = ["TestsFlextTestsTemporaryDirectory"]
