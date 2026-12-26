"""Contract that every Singer target of the workspace runs.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, ClassVar

from flext_tests import FlextTestsCase, tm, u

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from flext_tests import t


class FlextTestsSingerTargetContract(FlextTestsCase, ABC):
    """A target stores the record it receives, or its command fails.

    A test module subclasses it and declares the console entry point, the arguments
    and where the stored records are. ADR-006: only a stored record moves the
    position, because the next run starts there and never sends the record again.
    """

    schema: ClassVar[t.JsonDict] = {
        "type": "object",
        "properties": {"id": {"type": "string"}},
    }
    record: ClassVar[t.JsonDict] = {"id": "1"}

    @staticmethod
    @abstractmethod
    def main(args: t.StrSequence) -> int:
        """Run the console entry point of the target."""

    @staticmethod
    @abstractmethod
    def arguments(directory: Path) -> t.StrSequence:
        """Give the command its arguments; ``directory`` belongs to the test."""

    @staticmethod
    @abstractmethod
    def stored(directory: Path) -> int:
        """Count the records in the real destination of the target."""

    def test_only_a_stored_record_moves_the_position(self, tmp_path: Path) -> None:
        """Exit 0 means one stored record and its position; a failure returns none."""
        messages: Sequence[t.JsonDict] = (
            {
                "type": "SCHEMA",
                "stream": "contract",
                "schema": self.schema,
                "key_properties": ["id"],
            },
            {"type": "RECORD", "stream": "contract", "record": self.record},
            {"type": "STATE", "value": {"position": 1}},
        )
        output = u.Tests.cli_in_process(
            self.main,
            self.arguments(tmp_path),
            stdin="\n".join(u.Cli.json_dumps(message).unwrap() for message in messages),
        )
        positions = output.stdout.splitlines()
        if output.exit_code:
            tm.that(positions, eq=[])
            return
        tm.that(self.stored(tmp_path), eq=1)
        tm.that(positions, eq=['{"position":1}'])


__all__: list[str] = ["FlextTestsSingerTargetContract"]
