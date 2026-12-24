"""Private file read test mixins.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from tests import c, m, p, t, tf, tm, u

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextTestsFilesRead:
    """File read tests."""

    @staticmethod
    def test_read_text_file(tmp_path: Path) -> None:
        """Test read() returns text content for .txt files."""
        manager = tf(base_dir=tmp_path)
        path = manager.create("hello world", "test.txt")
        result = manager.read(path)
        _ = u.Tests.assert_success(result)
        tm.that(result.value, eq="hello world")

    @staticmethod
    def test_read_binary_file(tmp_path: Path) -> None:
        """Test read() returns bytes content for .bin files."""
        manager = tf(base_dir=tmp_path)
        path = manager.create(
            b"\x00\x01\x02",
            "data.bin",
            options=tf.CreateOptions(fmt=c.Tests.FILE_FORMAT_BIN),
        )
        result = manager.read(path)
        _ = u.Tests.assert_success(result)
        tm.that(result.value, eq=b"\x00\x01\x02")

    @staticmethod
    def test_read_json_file(tmp_path: Path) -> None:
        """Test read() returns validated ConfigMap content for .json files."""
        manager = tf(base_dir=tmp_path)
        content_root: t.JsonMapping = {"key": "value", "number": 42}
        content = m.ConfigMap.model_validate(content_root)
        path = manager.create(content, "settings.json")
        result = manager.read(path)
        _ = u.Tests.assert_success(result)
        tm.that(result.value, eq=content)

    @staticmethod
    def test_read_json_file_into_model(tmp_path: Path) -> None:
        """Test read() validates serialized JSON into the requested model."""
        manager = tf(base_dir=tmp_path)
        expected = m.Tests.ContentMeta(key_count=2, model_valid=True)
        path = tmp_path / "content-meta.json"
        _ = path.write_text(expected.model_dump_json())
        tm.that(isinstance(m.Tests.ContentMeta, p.Tests.ModelReader))
        params = m.Tests.ReadParams(path=path, model_cls=m.Tests.ContentMeta)
        tm.that(params.model_cls is m.Tests.ContentMeta)
        result = manager.read(path, model_cls=m.Tests.ContentMeta)
        actual = u.Tests.assert_success(result)
        tm.that(actual, is_=m.Tests.ContentMeta)
        tm.that(actual, eq=expected)

    @staticmethod
    def test_read_yaml_file(tmp_path: Path) -> None:
        """Test read() returns dict content for .yaml files."""
        manager = tf(base_dir=tmp_path)
        content: p.ConfigMap = m.ConfigMap(root={"name": "test", "enabled": True})
        path = manager.create(content, "settings.yaml")
        result = manager.read(path)
        _ = u.Tests.assert_success(result)
        read_value = m.ConfigMap.model_validate(result.value)
        tm.ok(read_value.model_dump() == content.model_dump())

    @staticmethod
    def test_read_csv_file(tmp_path: Path) -> None:
        """Test read() returns Sequence[list] content for .csv files."""
        manager = tf(base_dir=tmp_path)
        content = [["a", "b"], [c.ParserBooleanToken.ONE, "2"]]
        path = manager.create(content, "data.csv")
        result = manager.read(
            path,
            options=tf.ReadOptions(has_headers=False),
        )
        _ = u.Tests.assert_success(result)
        data = result.value
        tm.that(data, is_=list)
        tm.that(len(data), eq=2)

    @staticmethod
    def test_read_csv_file_with_headers(tmp_path: Path) -> None:
        """Test read() CSV with headers skips first row by default."""
        manager = tf(base_dir=tmp_path)
        content = [
            ["header1", "header2"],
            [c.ParserBooleanToken.ONE, "2"],
            ["3", "4"],
        ]
        path = manager.create(
            content,
            "data.csv",
            options=tf.CreateOptions(headers=None),
        )
        result = manager.read(path)
        _ = u.Tests.assert_success(result)
        data = result.value
        tm.that(data, is_=list)
        tm.that(len(data), eq=2)

    @staticmethod
    def test_read_invalid_yaml_fails_as_invalid_yaml(tmp_path: Path) -> None:
        """Invalid YAML is a read failure, never its raw text."""
        manager = tf(base_dir=tmp_path)
        path = tmp_path / "broken.yaml"
        path.write_text("key: [unclosed\n", encoding="utf-8")
        result = manager.read(path)
        _ = u.Tests.assert_failure(result)
        tm.that(result.error or "", has="Invalid YAML")

    @staticmethod
    def test_read_nonexistent_file(tmp_path: Path) -> None:
        """Test read() returns failure for non-existent file.

        Raises:
            TypeError: If Expected error to be not None.

        """
        manager = tf(base_dir=tmp_path)
        path = tmp_path / "nonexistent.txt"
        result = manager.read(path)
        _ = u.Tests.assert_failure(result)
        tm.that(result.error, none=False)
        if result.error is None:
            error_msg = "Expected error to be not None"
            raise TypeError(error_msg)
        tm.that(
            (
                "not found" in result.error.lower()
                or "not exist" in result.error.lower()
            ),
            eq=True,
        )

    @staticmethod
    def test_read_explicit_format(tmp_path: Path) -> None:
        """Test read() with explicit format override."""
        manager = tf(base_dir=tmp_path)
        path = manager.create(
            "plain text",
            "data.dat",
            options=tf.CreateOptions(fmt=c.Tests.FILE_FORMAT_TEXT),
        )
        result = manager.read(
            path,
            options=tf.ReadOptions(
                fmt=c.Tests.FILE_FORMAT_TEXT,
            ),
        )
        _ = u.Tests.assert_success(result)
        tm.that(result.value, eq="plain text")
