"""Private file compare test mixins.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import tests

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextTestsFilesCompare:
    """File comparison tests."""

    @staticmethod
    def test_compare_identical_content(tmp_path: Path) -> None:
        """Test compare() returns True for identical content."""
        manager = tests.tf(base_dir=tmp_path)
        path1 = manager.create("same content", "file1.txt")
        path2 = manager.create("same content", "file2.txt")
        result = manager.compare(path1, path2)
        _ = tests.u.Tests.assert_success(result)
        tests.tm.ok(result.value is True)

    @staticmethod
    def test_compare_different_content(tmp_path: Path) -> None:
        """Test compare() returns False for different content."""
        manager = tests.tf(base_dir=tmp_path)
        path1 = manager.create("content A", "file1.txt")
        path2 = manager.create("content B", "file2.txt")
        result = manager.compare(path1, path2)
        _ = tests.u.Tests.assert_success(result)
        tests.tm.ok(result.value is False)

    @staticmethod
    def test_compare_size_mode(tmp_path: Path) -> None:
        """Test compare() in size mode."""
        manager = tests.tf(base_dir=tmp_path)
        path1 = manager.create("12345", "file1.txt")
        path2 = manager.create("abcde", "file2.txt")
        result = manager.compare(
            path1,
            path2,
            options=tests.m.Tests.CompareOptions(mode=tests.c.Tests.CompareMode.SIZE),
        )
        _ = tests.u.Tests.assert_success(result)
        tests.tm.ok(result.value is True)

    @staticmethod
    def test_compare_size_mode_different(tmp_path: Path) -> None:
        """Test compare() in size mode with different sizes."""
        manager = tests.tf(base_dir=tmp_path)
        path1 = manager.create("short", "file1.txt")
        path2 = manager.create("much longer content", "file2.txt")
        result = manager.compare(
            path1,
            path2,
            options=tests.m.Tests.CompareOptions(mode=tests.c.Tests.CompareMode.SIZE),
        )
        _ = tests.u.Tests.assert_success(result)
        tests.tm.ok(result.value is False)

    @staticmethod
    def test_compare_hash_mode(tmp_path: Path) -> None:
        """Test compare() in hash mode."""
        manager = tests.tf(base_dir=tmp_path)
        path1 = manager.create("identical", "file1.txt")
        path2 = manager.create("identical", "file2.txt")
        result = manager.compare(
            path1,
            path2,
            options=tests.m.Tests.CompareOptions(mode=tests.c.Tests.CompareMode.HASH),
        )
        _ = tests.u.Tests.assert_success(result)
        tests.tm.ok(result.value is True)

    @staticmethod
    def test_compare_lines_mode(tmp_path: Path) -> None:
        """Test compare() in lines mode compares actual line content."""
        manager = tests.tf(base_dir=tmp_path)
        path1 = manager.create("line1\nline2\nline3", "file1.txt")
        path2 = manager.create("line1\nline2\nline3", "file2.txt")
        result = manager.compare(
            path1,
            path2,
            options=tests.m.Tests.CompareOptions(mode=tests.c.Tests.CompareMode.LINES),
        )
        _ = tests.u.Tests.assert_success(result)
        tests.tm.ok(result.value is True)

    @staticmethod
    def test_compare_lines_mode_different(tmp_path: Path) -> None:
        """Test compare() in lines mode returns False for different content."""
        manager = tests.tf(base_dir=tmp_path)
        path1 = manager.create("line1\nline2\nline3", "file1.txt")
        path2 = manager.create("a\nb\nc", "file2.txt")
        result = manager.compare(
            path1,
            path2,
            options=tests.m.Tests.CompareOptions(mode=tests.c.Tests.CompareMode.LINES),
        )
        _ = tests.u.Tests.assert_success(result)
        tests.tm.ok(result.value is False)

    @staticmethod
    def test_compare_ignore_whitespace(tmp_path: Path) -> None:
        """Test compare() ignoring whitespace."""
        manager = tests.tf(base_dir=tmp_path)
        path1 = manager.create("hello world", "file1.txt")
        path2 = manager.create("hello  world", "file2.txt")
        result = manager.compare(
            path1,
            path2,
            options=tests.m.Tests.CompareOptions(ignore_ws=True),
        )
        _ = tests.u.Tests.assert_success(result)
        tests.tm.ok(result.value is True)

    @staticmethod
    def test_compare_ignore_case(tmp_path: Path) -> None:
        """Test compare() ignoring case."""
        manager = tests.tf(base_dir=tmp_path)
        path1 = manager.create("Hello World", "file1.txt")
        path2 = manager.create("hello world", "file2.txt")
        result = manager.compare(
            path1,
            path2,
            options=tests.m.Tests.CompareOptions(ignore_case=True),
        )
        _ = tests.u.Tests.assert_success(result)
        tests.tm.ok(result.value is True)

    @staticmethod
    def test_compare_pattern_match(tmp_path: Path) -> None:
        """Test compare() with pattern matching."""
        manager = tests.tf(base_dir=tmp_path)
        path1 = manager.create("ERROR: something failed", "file1.txt")
        path2 = manager.create("ERROR: other failure", "file2.txt")
        result = manager.compare(
            path1,
            path2,
            options=tests.m.Tests.CompareOptions(pattern="ERROR"),
        )
        _ = tests.u.Tests.assert_success(result)
        tests.tm.ok(result.value is True)

    @staticmethod
    def test_compare_pattern_no_match(tmp_path: Path) -> None:
        """Test compare() pattern matching when one file doesn't match."""
        manager = tests.tf(base_dir=tmp_path)
        path1 = manager.create("ERROR: something failed", "file1.txt")
        path2 = manager.create("Success: all good", "file2.txt")
        result = manager.compare(
            path1,
            path2,
            options=tests.m.Tests.CompareOptions(pattern="ERROR"),
        )
        _ = tests.u.Tests.assert_success(result)
        tests.tm.ok(result.value is False)

    @staticmethod
    def test_compare_json_mappings_ignore_key_order(tmp_path: Path) -> None:
        """Two JSON files compare as mappings, whatever their key order."""
        manager = tests.tf(base_dir=tmp_path)
        path1 = manager.create(tests.m.ConfigMap(root={"a": 1, "b": 2}), "first.json")
        path2 = manager.create(tests.m.ConfigMap(root={"b": 2, "a": 1}), "second.json")
        result = manager.compare(path1, path2)
        _ = tests.u.Tests.assert_success(result)
        tests.tm.ok(result.value)

    @staticmethod
    def test_compare_invalid_json_surfaces_the_parse_error(
        tmp_path: Path,
    ) -> None:
        """A structured pair that does not parse fails; it is never text-compared."""
        manager = tests.tf(base_dir=tmp_path)
        path1 = tmp_path / "first.json"
        path2 = tmp_path / "second.json"
        for path in (path1, path2):
            path.write_text('{"a": 1', encoding="utf-8")
        result = manager.compare(path1, path2)
        _ = tests.u.Tests.assert_failure(result)

    @staticmethod
    def test_compare_nonexistent_file(tmp_path: Path) -> None:
        """Test compare() returns failure for non-existent file."""
        manager = tests.tf(base_dir=tmp_path)
        path1 = manager.create("content", "file1.txt")
        path2 = tmp_path / "nonexistent.txt"
        result = manager.compare(path1, path2)
        _ = tests.u.Tests.assert_failure(result)
