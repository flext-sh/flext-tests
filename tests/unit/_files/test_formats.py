"""Private file format creation test mixins.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import tests

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextTestsFilesFormats:
    """File format creation tests."""

    @staticmethod
    def test_create_text_auto_detect(tmp_path: Path) -> None:
        """Test create() auto-detects text from str content."""
        manager = tests.tf(base_dir=tmp_path)
        path = manager.create("hello world", "test.txt")
        tests.tm.ok(path.exists())
        tests.tm.that(path.read_text(), eq="hello world")
        tests.tm.that(path.suffix, eq=".txt")

    @staticmethod
    def test_create_binary_auto_detect(tmp_path: Path) -> None:
        """Test create() auto-detects binary from bytes content."""
        manager = tests.tf(base_dir=tmp_path)
        path = manager.create(b"\x00\x01\x02", "data.bin")
        tests.tm.ok(path.exists())
        tests.tm.that(path.read_bytes(), eq=b"\x00\x01\x02")

    @staticmethod
    def test_create_json_auto_detect_from_dict(tmp_path: Path) -> None:
        """Test create() auto-detects JSON from dict content."""
        manager = tests.tf(base_dir=tmp_path)
        content: tests.p.ConfigMap = tests.m.ConfigMap(
            root={"key": "value", "number": 42}
        )
        path = manager.create(content, "settings.json")
        tests.tm.ok(path.exists())
        empty_data: tests.t.JsonMapping = {}
        data = tests.u.Cli.json_read(path).unwrap_or(empty_data)
        tests.tm.that(data, eq=content.root)

    @staticmethod
    def test_create_yaml_auto_detect_from_extension(tmp_path: Path) -> None:
        """Test create() auto-detects YAML from .yaml extension."""
        manager = tests.tf(base_dir=tmp_path)
        content: tests.p.ConfigMap = tests.m.ConfigMap(
            root={"name": "test", "enabled": True}
        )
        path = manager.create(content, "settings.yaml")
        tests.tm.ok(path.exists())
        empty_data: tests.t.JsonMapping = {}
        data = tests.u.Cli.yaml_parse(path.read_text()).unwrap_or(empty_data)
        tests.tm.that(data, eq=content.root)

    @staticmethod
    def test_create_csv_auto_detect_from_list(tmp_path: Path) -> None:
        """Test create() auto-detects CSV from Sequence[list] content."""
        manager = tests.tf(base_dir=tmp_path)
        content = [["a", "b"], [tests.c.ParserBooleanToken.ONE, "2"]]
        path = manager.create(content, "data.csv")
        tests.tm.ok(path.exists())
        lines = path.read_text().strip().split("\n")
        tests.tm.that(len(lines), eq=2)

    @staticmethod
    def test_create_csv_with_headers(tmp_path: Path) -> None:
        """Test create() CSV with explicit headers."""
        manager = tests.tf(base_dir=tmp_path)
        content = [[tests.c.ParserBooleanToken.ONE, "2"], ["3", "4"]]
        path = manager.create(
            content,
            "data.csv",
            options=tests.tf.CreateOptions(headers=["col1", "col2"]),
        )
        tests.tm.ok(path.exists())
        lines = path.read_text().strip().split("\n")
        tests.tm.that(lines[0], eq="col1,col2")
        tests.tm.that(len(lines), eq=3)

    @staticmethod
    def test_create_explicit_format(tmp_path: Path) -> None:
        """Test create() with explicit format override."""
        manager = tests.tf(base_dir=tmp_path)
        path = manager.create(
            b"raw bytes",
            "data.dat",
            options=tests.tf.CreateOptions(fmt=tests.c.Tests.FILE_FORMAT_BIN),
        )
        tests.tm.ok(path.exists())
        tests.tm.that(path.read_bytes(), eq=b"raw bytes")

    @staticmethod
    def test_create_custom_encoding(tmp_path: Path) -> None:
        """Test create() with custom encoding."""
        manager = tests.tf(base_dir=tmp_path)
        path = manager.create(
            "áéíóú",
            "unicode.txt",
            options=tests.tf.CreateOptions(enc="utf-16"),
        )
        tests.tm.ok(path.exists())
        tests.tm.that(path.read_text(encoding="utf-16"), eq="áéíóú")

    @staticmethod
    def test_create_json_custom_indent(tmp_path: Path) -> None:
        """Test create() JSON with custom indentation."""
        manager = tests.tf(base_dir=tmp_path)
        content = tests.m.ConfigMap(root={"key": "value"})
        path = manager.create(
            content,
            "settings.json",
            options=tests.tf.CreateOptions(indent=4),
        )
        tests.tm.ok(path.exists())
        text = path.read_text()
        tests.tm.that(text, has="    ")

    @staticmethod
    def test_create_in_custom_directory(tmp_path: Path) -> None:
        """Test create() in custom directory."""
        manager = tests.tf(base_dir=tmp_path)
        custom_dir = tmp_path / "subdir"
        path = manager.create("content", "test.txt", directory=custom_dir)
        tests.tm.ok(path.exists())
        tests.tm.that(path.parent, eq=custom_dir)
