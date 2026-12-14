"""Private file read test mixins.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import tests

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextTestsFilesRead:
    """File read tests."""

    @staticmethod
    def test_read_text_file(tmp_path: Path) -> None:
        """Test read() returns text content for .txt files."""
        manager = tests.tf(base_dir=tmp_path)
        path = manager.create("hello world", "test.txt")
        result = manager.read(path)
        _ = tests.u.Tests.assert_success(result)
        tests.tm.that(result.value, eq="hello world")

    @staticmethod
    def test_read_binary_file(tmp_path: Path) -> None:
        """Test read() returns bytes content for .bin files."""
        manager = tests.tf(base_dir=tmp_path)
        path = manager.create(
            b"\x00\x01\x02",
            "data.bin",
            options=tests.tf.CreateOptions(fmt=tests.c.Tests.FILE_FORMAT_BIN),
        )
        result = manager.read(path)
        _ = tests.u.Tests.assert_success(result)
        tests.tm.that(result.value, eq=b"\x00\x01\x02")

    @staticmethod
    def test_read_json_file(tmp_path: Path) -> None:
        """Test read() returns validated ConfigMap content for .json files."""
        manager = tests.tf(base_dir=tmp_path)
        content_root: tests.t.JsonMapping = {"key": "value", "number": 42}
        content = tests.m.ConfigMap.model_validate(content_root)
        path = manager.create(content, "settings.json")
        result = manager.read(path)
        _ = tests.u.Tests.assert_success(result)
        tests.tm.that(result.value, eq=content)

    @staticmethod
    def test_read_json_file_into_model(tmp_path: Path) -> None:
        """Test read() validates serialized JSON into the requested model."""
        manager = tests.tf(base_dir=tmp_path)
        expected = tests.m.Tests.ContentMeta(key_count=2, model_valid=True)
        path = tmp_path / "content-meta.json"
        _ = path.write_text(expected.model_dump_json())
        tests.tm.that(isinstance(tests.m.Tests.ContentMeta, tests.p.Tests.ModelReader))
        params = tests.m.Tests.ReadParams(
            path=path, model_cls=tests.m.Tests.ContentMeta
        )
        tests.tm.that(params.model_cls is tests.m.Tests.ContentMeta)
        result = manager.read(path, model_cls=tests.m.Tests.ContentMeta)
        actual = tests.u.Tests.assert_success(result)
        tests.tm.that(actual, is_=tests.m.Tests.ContentMeta)
        tests.tm.that(actual, eq=expected)

    @staticmethod
    def test_read_yaml_file(tmp_path: Path) -> None:
        """Test read() returns dict content for .yaml files."""
        manager = tests.tf(base_dir=tmp_path)
        content: tests.p.ConfigMap = tests.m.ConfigMap(
            root={"name": "test", "enabled": True}
        )
        path = manager.create(content, "settings.yaml")
        result = manager.read(path)
        _ = tests.u.Tests.assert_success(result)
        read_value = tests.m.ConfigMap.model_validate(result.value)
        tests.tm.ok(read_value.model_dump() == content.model_dump())

    @staticmethod
    def test_read_csv_file(tmp_path: Path) -> None:
        """Test read() returns Sequence[list] content for .csv files."""
        manager = tests.tf(base_dir=tmp_path)
        content = [["a", "b"], [tests.c.ParserBooleanToken.ONE, "2"]]
        path = manager.create(content, "data.csv")
        result = manager.read(
            path,
            options=tests.tf.ReadOptions(has_headers=False),
        )
        _ = tests.u.Tests.assert_success(result)
        data = result.value
        tests.tm.that(data, is_=list)
        tests.tm.that(len(data), eq=2)

    @staticmethod
    def test_read_csv_file_with_headers(tmp_path: Path) -> None:
        """Test read() CSV with headers skips first row by default."""
        manager = tests.tf(base_dir=tmp_path)
        content = [
            ["header1", "header2"],
            [tests.c.ParserBooleanToken.ONE, "2"],
            ["3", "4"],
        ]
        path = manager.create(
            content,
            "data.csv",
            options=tests.tf.CreateOptions(headers=None),
        )
        result = manager.read(path)
        _ = tests.u.Tests.assert_success(result)
        data = result.value
        tests.tm.that(data, is_=list)
        tests.tm.that(len(data), eq=2)

    @staticmethod
    def test_read_invalid_yaml_fails_as_invalid_yaml(tmp_path: Path) -> None:
        """Invalid YAML is a read failure, never its raw text."""
        manager = tests.tf(base_dir=tmp_path)
        path = tmp_path / "broken.yaml"
        path.write_text("key: [unclosed\n", encoding="utf-8")
        result = manager.read(path)
        _ = tests.u.Tests.assert_failure(result)
        tests.tm.that(result.error or "", has="Invalid YAML")

    @staticmethod
    def test_read_nonexistent_file(tmp_path: Path) -> None:
        """Test read() returns failure for non-existent file.

        Raises:
            TypeError: If Expected error to be not None.

        """
        manager = tests.tf(base_dir=tmp_path)
        path = tmp_path / "nonexistent.txt"
        result = manager.read(path)
        _ = tests.u.Tests.assert_failure(result)
        tests.tm.that(result.error, none=False)
        if result.error is None:
            error_msg = "Expected error to be not None"
            raise TypeError(error_msg)
        tests.tm.that(
            (
                "not found" in result.error.lower()
                or "not exist" in result.error.lower()
            ),
            eq=True,
        )

    @staticmethod
    def test_read_explicit_format(tmp_path: Path) -> None:
        """Test read() with explicit format override."""
        manager = tests.tf(base_dir=tmp_path)
        path = manager.create(
            "plain text",
            "data.dat",
            options=tests.tf.CreateOptions(fmt=tests.c.Tests.FILE_FORMAT_TEXT),
        )
        result = manager.read(
            path,
            options=tests.tf.ReadOptions(
                fmt=tests.c.Tests.FILE_FORMAT_TEXT,
            ),
        )
        _ = tests.u.Tests.assert_success(result)
        tests.tm.that(result.value, eq="plain text")
