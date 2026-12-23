"""Public file metadata and ownership-aware cleanup contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

import flext_infra

import tests
from tests import c, p


class TestsFlextTestsFilesInfoCleanup:
    """Observe files, directory ownership, cleanup failures and repeated cleanup."""

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("content", "expected"),
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                None, {"exists": False}, id="missing"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                "line1\nline2\nline3",
                {
                    "exists": True,
                    "size": {"gt": 0},
                    "lines": 3,
                    "encoding": c.Tests.DEFAULT_ENCODING,
                    "is_empty": False,
                    "first_line": "line1",
                },
                id="populated",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                "",
                {"exists": True, "size": 0, "is_empty": True, "first_line": ""},
                id="empty",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                "first line\nsecond line\nthird line",
                {"lines": 3, "first_line": "first line"},
                id="multiline",
            ),
        ],
    )
    def test_file_info(
        tmp_path: Path,
        content: str | None,
        expected: Mapping[str, p.Tests.MatcherOption],
    ) -> None:
        """Report metadata for missing, empty and multiline public file inputs."""
        with tests.FlextTestsFiles(base_dir=tmp_path) as manager:
            path = (
                tmp_path / "test.txt"
                if content is None
                else manager.create(content, "test.txt")
            )
            tests.tm.that(
                tests.tm.ok(manager.info(path)),
                is_=tests.FlextTestsFiles.FileInfo,
                attrs_match=expected,
            )

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "already_removed", [False, True], ids=["present", "removed"]
    )
    def test_cleanup_files_is_idempotent(
        tmp_path: Path, *, already_removed: bool
    ) -> None:
        """Remove every owned file and accept files already removed."""
        manager = tests.FlextTestsFiles(base_dir=tmp_path)
        paths = [
            manager.create(f"content{index}", f"file{index}.txt") for index in range(2)
        ]
        tests.tm.that([path.exists() for path in paths], eq=[True, True])
        if already_removed:
            for path in paths:
                path.unlink()
        manager.cleanup()
        manager.cleanup()
        tests.tm.that([path.exists() for path in paths], eq=[False, False])
        tests.tm.that(manager.created_files, empty=True)
        tests.tm.that(tmp_path.is_dir(), eq=True)

    @staticmethod
    def test_cleanup_owned_directory() -> None:
        """Track and remove the temporary directory allocated without a base."""
        manager = tests.FlextTestsFiles()
        directory = manager.create("content", "test.txt").parent
        tests.tm.that(directory.is_dir(), eq=True)
        tests.tm.that(manager.created_dirs, has=directory, length_gte=1)
        manager.cleanup()
        tests.tm.that(directory.exists(), eq=False)
        tests.tm.that(manager.created_dirs, empty=True)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "relative",
        [None, "custom", "nested/subdir"],
        ids=["base", "explicit", "nested"],
    )
    def test_create_directory_precedence(tmp_path: Path, relative: str | None) -> None:
        """Honor an explicit directory over the base and create missing parents."""
        directory = tmp_path / relative if relative is not None else None
        with tests.FlextTestsFiles(base_dir=tmp_path) as manager:
            path = manager.create("content", "test.txt", directory=directory)
            tests.tm.that(path.parent, eq=directory or tmp_path)
            tests.tm.that(path.is_file(), eq=True)
        tests.tm.that(path.exists(), eq=False)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "target_exists", [True, False], ids=["existing", "broken"]
    )
    def test_cleanup_file_symlink_preserves_target(
        tmp_path: Path, *, target_exists: bool
    ) -> None:
        """Unlink a replaced file without chmod or removal of its target."""
        target = tmp_path / "external.txt"
        if target_exists:
            target.write_text("external", encoding=c.Tests.DEFAULT_ENCODING)
            target.chmod(c.Tests.PERMISSION_READONLY_FILE)
        original_mode = target.stat().st_mode if target_exists else None
        with tests.FlextTestsFiles(base_dir=tmp_path) as manager:
            path = manager.create("owned", "owned.txt")
            path.unlink()
            path.symlink_to(target)
        tests.tm.that(path.is_symlink(), eq=False)
        tests.tm.that(target.exists(), eq=target_exists)
        if target_exists:
            tests.tm.that(target.stat().st_mode, eq=original_mode)
            tests.tm.that(
                target.read_text(encoding=c.Tests.DEFAULT_ENCODING), eq="external"
            )
        tests.tm.that(manager.created_files, empty=True)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "target_exists", [True, False], ids=["existing", "broken"]
    )
    def test_cleanup_directory_symlink_preserves_target(
        tmp_path: Path, *, target_exists: bool
    ) -> None:
        """Preserve the target files when an owned directory becomes a symlink."""
        target = tmp_path / "external"
        if target_exists:
            target.mkdir()
            (target / "owned.txt").write_text(
                "external", encoding=c.Tests.DEFAULT_ENCODING
            )
        with tests.FlextTestsFiles() as manager:
            path = manager.create("owned", "owned.txt")
            directory = path.parent
            path.unlink()
            directory.rmdir()
            directory.symlink_to(target, target_is_directory=True)
        tests.tm.that(directory.is_symlink(), eq=False)
        tests.tm.that(target.exists(), eq=target_exists)
        if target_exists:
            tests.tm.that(
                (target / "owned.txt").read_text(encoding=c.Tests.DEFAULT_ENCODING),
                eq="external",
            )
        tests.tm.that(manager.created_files, empty=True)
        tests.tm.that(manager.created_dirs, empty=True)

    @staticmethod
    def test_cleanup_failure_preserves_pending_path(tmp_path: Path) -> None:
        """Propagate a real filesystem failure and retain pending ownership."""
        manager = tests.FlextTestsFiles(base_dir=tmp_path)
        path = manager.create("owned", "owned.txt")
        path.unlink()
        path.mkdir()
        completed = manager.create("removed before failure", "completed.txt")
        with flext_infra.FlextInfraTestRunner.nodes.raises(OSError):
            manager.cleanup()
        tests.tm.that(manager.created_files, eq=[path])
        tests.tm.that(path.is_dir(), eq=True)
        tests.tm.that(completed.exists(), eq=False)
        path.rmdir()
        manager.cleanup()
        tests.tm.that(manager.created_files, empty=True)
