"""Private file content metadata test mixins.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import tests
from tests import m

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextTestsFilesContentMeta:
    """File content metadata tests."""

    @staticmethod
    def test_info_parse_content_json_dict(tmp_path: Path) -> None:
        """Test info() with parse_content=True for JSON dict."""
        manager = tests.tf(base_dir=tmp_path)
        path = manager.create(
            m.ConfigMap(root={"key1": "value1", "key2": "value2"}),
            "settings.json",
        )
        result = manager.info(path, parse_content=True)
        _ = tests.u.Tests.assert_success(result)
        info = result.value
        content_meta = tests.tm.not_none(info.content_meta)
        tests.tm.that(content_meta.key_count, eq=2)
        tests.tm.that(content_meta.item_count, none=True)

    @staticmethod
    def test_info_parse_content_json_list(tmp_path: Path) -> None:
        """Test info() with parse_content=True for JSON list."""
        manager = tests.tf(base_dir=tmp_path)
        content = tests.u.Cli.json_dumps([1, 2, 3, 4, 5]).unwrap()
        path = tmp_path / "list.json"
        _ = path.write_text(content)
        result = manager.info(path, parse_content=True)
        _ = tests.u.Tests.assert_success(result)
        info = result.value
        content_meta = tests.tm.not_none(info.content_meta)
        tests.tm.that(content_meta.key_count, none=True)
        tests.tm.that(content_meta.item_count, eq=5)

    @staticmethod
    def test_info_parse_content_yaml_dict(tmp_path: Path) -> None:
        """Test info() with parse_content=True for YAML dict."""
        manager = tests.tf(base_dir=tmp_path)
        path = manager.create(
            m.ConfigMap(root={"a": 1, "b": 2, "c": 3}),
            "settings.yaml",
        )
        result = manager.info(path, parse_content=True)
        _ = tests.u.Tests.assert_success(result)
        info = result.value
        content_meta = tests.tm.not_none(info.content_meta)
        tests.tm.that(content_meta.key_count, eq=3)

    @staticmethod
    def test_info_parse_content_csv(tmp_path: Path) -> None:
        """Test info() with parse_content=True for CSV."""
        manager = tests.tf(base_dir=tmp_path)
        csv_content = "name,age,city\nAlice,30,NYC\nBob,25,LA\n"
        path = tmp_path / "data.csv"
        _ = path.write_text(csv_content)
        result = manager.info(path, parse_content=True, detect_fmt=True)
        _ = tests.u.Tests.assert_success(result)
        info = result.value
        content_meta = tests.tm.not_none(info.content_meta)
        tests.tm.that(content_meta.row_count, eq=3)
        tests.tm.that(content_meta.column_count, eq=3)

    @staticmethod
    def test_info_validate_model_success(tmp_path: Path) -> None:
        """Test info() with validate_model for valid model."""

        class SimpleModel(m.BaseModel):
            name: str
            age: int

        manager = tests.tf(base_dir=tmp_path)
        path = manager.create(
            m.ConfigMap(root={"name": "Alice", "age": 30}),
            "user.json",
        )
        result = manager.info(path, validate_model=SimpleModel)
        _ = tests.u.Tests.assert_success(result)
        info = result.value
        content_meta = tests.tm.not_none(info.content_meta)
        tests.tm.ok(content_meta.model_valid is True)
        tests.tm.that(content_meta.model_name, eq="SimpleModel")

    @staticmethod
    def test_info_validate_model_failure(tmp_path: Path) -> None:
        """Test info() with validate_model for invalid model."""

        class StrictModel(m.BaseModel):
            required_field: str

        manager = tests.tf(base_dir=tmp_path)
        path = manager.create(
            m.ConfigMap(root={"other_field": "value"}),
            "invalid.json",
        )
        result = manager.info(path, validate_model=StrictModel)
        _ = tests.u.Tests.assert_success(result)
        info = result.value
        content_meta = tests.tm.not_none(info.content_meta)
        tests.tm.ok(content_meta.model_valid is False)
        tests.tm.that(content_meta.model_name, eq="StrictModel")
