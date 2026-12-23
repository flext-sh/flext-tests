"""File-context helpers for FlextTestsFiles.

Temporary file bundles and temporary directory context managers.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import tempfile
from collections.abc import Generator, Mapping, MutableMapping
from contextlib import contextmanager
from pathlib import Path

import flext_tests
from flext_tests import t
from flext_tests._utilities import _files
from flext_tests._utilities._files import FlextTestsUtilitiesFilesReading


class FlextTestsUtilitiesFilesContexts(FlextTestsUtilitiesFilesReading):
    """Context managers for temporary files and directories."""

    @classmethod
    @contextmanager
    def files(
        cls,
        content: Mapping[str, t.Tests.FileContentPlain],
        *,
        directory: Path | None = None,
        ext: str | None = None,
        extract_result: bool = True,
        **kwargs: t.Tests.TestobjectSerializable,
    ) -> Generator[Mapping[str, Path]]:
        """Create temporary files with auto-cleanup.

        Supports Pydantic models, dicts, lists, and raw content.
        Options are validated once before any file is created.
        Validation and filesystem errors propagate from their owning operations.

        Args:
            content: Dict mapping names to content (str, bytes, dict, list, m.BaseModel)
            directory: Base directory (temp if None)
            ext: Default extension if not in name
            extract_result: Auto-extract r values (default: True)
            **kwargs: Passed to create()

        Yields:
            Dict mapping names to paths.

        """
        validated_kwargs = flext_tests.m.Tests.CreateKwargsParams.model_validate(kwargs)
        options = _files.FlextTestsUtilitiesFilesCreation.CreateOptions(
            fmt=validated_kwargs.fmt,
            enc=validated_kwargs.enc,
            indent=validated_kwargs.indent,
            delim=validated_kwargs.delim,
            headers=validated_kwargs.headers,
            readonly=validated_kwargs.readonly,
            extract_result=extract_result,
        )
        manager = cls._create_file_manager(directory)
        try:
            paths: MutableMapping[str, Path] = {}
            default_ext = ext or flext_tests.c.Tests.DEFAULT_EXTENSION
            for name, data_raw in content.items():
                data: t.Tests.FileContentPlain = data_raw
                filename = name if "." in name else f"{name}{default_ext}"
                if "." not in name and isinstance(
                    data,
                    (
                        Mapping,
                        flext_tests.m.BaseModel,
                        flext_tests.m.ConfigMap,
                        flext_tests.m.Dict,
                    ),
                ):
                    filename = f"{name}.json"
                else:
                    is_nested_sequence = "." not in name and cls._is_nested_rows(data)
                    if is_nested_sequence:
                        filename = f"{name}.csv"
                path = manager.create(
                    cls._coerce_file_content(data),
                    filename,
                    directory=validated_kwargs.directory,
                    options=options,
                )
                paths[name] = path
            yield paths
        finally:
            manager.cleanup()

    @staticmethod
    @contextmanager
    def temporary_directory() -> Generator[Path]:
        """Create and manage a temporary directory.

        Yields:
            Path to temporary directory that is automatically cleaned up.

        """
        with tempfile.TemporaryDirectory() as temp_dir:
            yield Path(temp_dir)


__all__: list[str] = ["FlextTestsUtilitiesFilesContexts"]
