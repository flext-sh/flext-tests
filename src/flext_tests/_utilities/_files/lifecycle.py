"""Lifecycle helpers for FlextTestsFiles.

Covers cleanup tracking and base-directory resolution. The tracked state and
the context-manager protocol live on the composing ``FlextTestsFiles`` model.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

import flext_tests

if TYPE_CHECKING:
    from collections.abc import Sequence
    from typing import Self


class FlextTestsUtilitiesFilesLifecycle:
    """File-manager lifecycle: cleanup and base_dir resolution."""

    if TYPE_CHECKING:
        base_dir: Path | None
        _created_files: list[Path]
        _created_dirs: list[Path]

    @classmethod
    def _create_file_manager(cls, _base_dir: Path | None, /) -> Self:
        """Construct the concrete validated file manager."""
        raise NotImplementedError

    @property
    def created_dirs(self) -> Sequence[Path]:
        """The list of created directories."""
        return self._created_dirs

    @property
    def created_files(self) -> Sequence[Path]:
        """The list of created files."""
        return self._created_files

    def cleanup(self) -> None:
        """Remove owned artifacts and unlink tracked symlinks.

        A failed removal propagates its OSError and remains tracked. Completed
        removals leave the tracking lists immediately, so cleanup is idempotent.
        """
        for path in tuple(self._created_dirs):
            if path.is_symlink():
                path.unlink()
                self._created_dirs.remove(path)
        while self._created_files:
            path = self._created_files[-1]
            if not path.is_symlink() and path.is_file():
                path.chmod(
                    flext_tests.c.Tests.PERMISSION_WRITABLE_FILE, follow_symlinks=False
                )
            path.unlink(missing_ok=True)
            self._created_files.pop()
        while self._created_dirs:
            path = self._created_dirs[-1]
            if path.is_symlink():
                path.unlink()
            elif path.exists():
                path.chmod(
                    flext_tests.c.Tests.PERMISSION_WRITABLE_DIR, follow_symlinks=False
                )
                shutil.rmtree(path)
            self._created_dirs.pop()

    def _resolve_directory(self, directory: Path | None) -> Path:
        """Resolve target directory for file creation.

        Returns:
            The resulting ``Path``.

        """
        target_dir = directory or self.base_dir
        if target_dir is not None:
            target_dir.mkdir(parents=True, exist_ok=True)
            return target_dir
        temp_dir = Path(tempfile.mkdtemp())
        self._created_dirs.append(temp_dir)
        return temp_dir


__all__: list[str] = ["FlextTestsUtilitiesFilesLifecycle"]
