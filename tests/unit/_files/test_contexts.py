"""Private file context and alias test mixins.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import flext_infra

import tests
from tests import c


class TestsFlextTestsFilesContexts:
    """File context and alias tests."""

    @staticmethod
    def test_files_context_manager_basic() -> None:
        """Test files() context manager creates temporary files."""
        with tests.FlextTestsFiles.files({"a": "content A", "b": "content B"}) as paths:
            tests.tm.that(paths, has="a")
            tests.tm.that(paths, has="b")
            tests.tm.ok(paths["a"].exists())
            tests.tm.ok(paths["b"].exists())
            tests.tm.that(paths["a"].read_text(), eq="content A")
            tests.tm.that(paths["b"].read_text(), eq="content B")
        tests.tm.ok(not paths["a"].exists())
        tests.tm.ok(not paths["b"].exists())

    @staticmethod
    def test_files_context_manager_json_auto_detect() -> None:
        """Test files() auto-detects JSON from dict content."""
        content = tests.m.ConfigMap(root={"key": "value"})
        with tests.FlextTestsFiles.files({"settings": content}) as paths:
            tests.tm.that(paths["settings"].suffix, eq=".json")
            empty_data: tests.t.JsonMapping = {}
            data = tests.u.Cli.json_read(paths["settings"]).unwrap_or(empty_data)
            tests.tm.that(data, eq=content.root)

    @staticmethod
    def test_files_context_manager_mixed_types() -> None:
        """Test files() handles mixed content types."""
        with tests.FlextTestsFiles.files({
            "text": "plain text",
            "json": tests.m.ConfigMap(root={"key": "value"}),
            "csv": [["a", "b"], [c.ParserBooleanToken.ONE, "2"]],
        }) as paths:
            tests.tm.that(paths["text"].read_text(), eq="plain text")
            tests.tm.that(
                tests.u.Cli.json_read(paths["json"]).unwrap(), eq={"key": "value"}
            )
            tests.tm.that(len(paths["csv"].read_text().strip().split("\n")), eq=2)

    @staticmethod
    def test_files_context_manager_custom_extension() -> None:
        """Test files() with custom default extension."""
        with tests.FlextTestsFiles.files({"file1": "content"}, ext=".md") as paths:
            tests.tm.that(paths["file1"].suffix, eq=".md")

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "relative", [".", "nested/subdir"], ids=["base", "nested"]
    )
    def test_files_context_manager_custom_directory(
        tmp_path: Path, relative: str
    ) -> None:
        """Test files() in custom directory."""
        directory = tmp_path / relative
        with tests.FlextTestsFiles.files(
            {"test": "content"}, directory=directory
        ) as paths:
            tests.tm.that(paths["test"].parent, eq=directory)
            tests.tm.that(directory.is_dir(), eq=True)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("option", "value"),
        [
            ("indent", -1),
            ("delim", ""),
            ("enc", ""),
            ("fmt", "invalid"),
            ("unknown", 1),
        ],
        ids=["indent", "delimiter", "encoding", "format", "unknown-option"],
    )
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "has_content", [True, False], ids=["populated", "empty"]
    )
    def test_files_rejects_invalid_options_before_effects(
        tmp_path: Path, option: str, value: str | int, *, has_content: bool
    ) -> None:
        """Validate options before every write, including empty file bundles."""
        directory = tmp_path / "not-created"
        content = {"artifact": "content"} if has_content else {}
        with (
            flext_infra.FlextInfraTestRunner.nodes.raises(tests.m.ValidationError),
            tests.FlextTestsFiles.files(
                content,
                directory=directory,
                ext=None,
                extract_result=True,
                **{option: value},
            ),
        ):
            tests.tm.reject("invalid options reached the context body")
        tests.tm.that(directory.exists(), eq=False)

    @staticmethod
    def test_files_cleans_up_when_consumer_raises(tmp_path: Path) -> None:
        """Preserve a consumer exception while removing owned artifacts."""
        failure = ValueError("consumer failed")
        with (
            flext_infra.FlextInfraTestRunner.nodes.raises(ValueError) as raised,
            tests.FlextTestsFiles.files(
                {"artifact.txt": "content"}, directory=tmp_path
            ) as paths,
        ):
            tests.tm.that(paths["artifact.txt"].read_text(), eq="content")
            raise failure
        tests.tm.that(raised.value is failure, truth=True)
        tests.tm.that((tmp_path / "artifact.txt").exists(), eq=False)

    @staticmethod
    def test_tf_alias_usage(tmp_path: Path) -> None:
        """Test FlextTestsFiles alias can be used to create files."""
        with tests.FlextTestsFiles(base_dir=tmp_path) as files:
            path = files.create("test content", "test.txt")
            tests.tm.ok(path.exists())

    @staticmethod
    def test_tf_files_context_manager() -> None:
        """Test FlextTestsFiles.files() context manager works."""
        with tests.FlextTestsFiles.files({"test": "content"}) as paths:
            tests.tm.ok(paths["test"].exists())

    @staticmethod
    def test_fileinfo_import_from_models() -> None:
        """Test the FileInfo model constructs from its public fields."""
        info = tests.m.Tests.FileInfo(exists=True, size=100, lines=5)
        tests.tm.ok(info.exists is True)
        tests.tm.that(info.size, eq=100)
        tests.tm.that(info.lines, eq=5)

    @staticmethod
    def test_fileinfo_all_fields() -> None:
        """Test FlextTestsFiles.FileInfo with all fields populated."""
        now = datetime.now(tz=UTC)
        info = tests.m.Tests.FileInfo(
            exists=True,
            path=Path("/test/file.txt"),
            size=1024,
            size_human="1.0 KB",
            lines=50,
            encoding="utf-8",
            is_empty=False,
            first_line="#!/usr/bin/env python",
            fmt="text",
            valid=True,
            created=now,
            modified=now,
            permissions=420,
            is_readonly=False,
            sha256="abc123" * 10 + "abcd",
        )
        tests.tm.ok(info.exists is True)
        tests.tm.that(info.size, eq=1024)
        tests.tm.that(info.size_human, eq="1.0 KB")
        tests.tm.that(info.lines, eq=50)
        tests.tm.that(info.fmt, eq="text")
        tests.tm.that(info.sha256, none=False)
