"""Behavior of the shared Singer target contract.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING, override

import flext_infra

from flext_tests import FlextTestsSingerTargetContract

if TYPE_CHECKING:
    from tests import t


class _FileTarget(FlextTestsSingerTargetContract):
    """A target that appends each record line to the file it is given."""

    @staticmethod
    @override
    def main(args: t.StrSequence) -> int:
        for line in sys.stdin:
            if '"RECORD"' in line:
                Path(args[0]).write_text(line, encoding="utf-8")
            if '"STATE"' in line:
                sys.stdout.write('{"position":1}\n')
        return 0

    @staticmethod
    @override
    def arguments(directory: Path) -> t.StrSequence:
        return [str(directory / "records")]

    @staticmethod
    @override
    def stored(directory: Path) -> int:
        records = directory / "records"
        return len(records.read_text("utf-8").splitlines()) if records.exists() else 0


class _LosingTarget(_FileTarget):
    """A target that returns the position without storing the record."""

    @staticmethod
    @override
    def main(args: t.StrSequence) -> int:
        _ = args
        sys.stdout.write('{"position":1}\n')
        return 0


class _FailingTarget(_LosingTarget):
    """A target that says it did not store the record."""

    @staticmethod
    @override
    def main(args: t.StrSequence) -> int:
        _ = args
        return 1


class _FailingTargetWithPosition(_LosingTarget):
    """A target that fails and still moves the position."""

    @staticmethod
    @override
    def main(args: t.StrSequence) -> int:
        _LosingTarget.main(args)
        return 1


class TestsFlextTestsSingerTargetContract:
    """The contract accepts an honest target and refuses a target that loses data."""

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "target", [_FileTarget, _FailingTarget]
    )
    def test_accepts_a_target_that_stores_or_fails(
        target: type[FlextTestsSingerTargetContract], tmp_path: Path
    ) -> None:
        """A stored record or an honest failure passes."""
        target().test_only_a_stored_record_moves_the_position(tmp_path)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "target", [_LosingTarget, _FailingTargetWithPosition]
    )
    def test_refuses_a_target_that_moves_the_position_alone(
        target: type[FlextTestsSingerTargetContract], tmp_path: Path
    ) -> None:
        """A position without its record fails the contract."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            target().test_only_a_stored_record_moves_the_position(tmp_path)
