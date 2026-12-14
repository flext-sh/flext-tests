"""Read-only capability for owned native test payload trees.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol, runtime_checkable

from flext_core import p

from flext_tests._typings import FlextTestsTypesBase

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator


class FlextTestsProtocolsPayload:
    """Consumer-owned native payload access; no serialization capability required."""

    @runtime_checkable
    class PayloadModel(p.BaseModel, Protocol):
        """Model leaf with the canonical model dump contract fixed at declaration."""

    @runtime_checkable
    class CapturedText(Protocol):
        """Read captured streams without depending on a concrete pytest result."""

        @property
        def out(self) -> str: ...

        @property
        def err(self) -> str: ...

    @runtime_checkable
    class OutputCapture(Protocol):
        """The public stream-reading capability provided by pytest capture."""

        def readouterr(self) -> FlextTestsProtocolsPayload.CapturedText: ...

    @runtime_checkable
    class NativeSequence(Protocol):
        """Native sequence capability at the ingress and comparison boundaries."""

        def __len__(self) -> int:
            """Return the number of native values."""
            ...

        def __iter__(
            self,
        ) -> Iterator[
            FlextTestsTypesBase.PayloadAtom
            | p.BaseModel
            | FlextTestsProtocolsPayload.NativeSequence
            | FlextTestsProtocolsPayload.NativeMapping
            | None
        ]:
            """Iterate native values, not owned payload nodes."""
            ...

        def __getitem__(
            self,
            index: int,
            /,
        ) -> (
            FlextTestsTypesBase.PayloadAtom
            | p.BaseModel
            | FlextTestsProtocolsPayload.NativeSequence
            | FlextTestsProtocolsPayload.NativeMapping
            | None
        ):
            """Read a native value by position."""
            ...

    @runtime_checkable
    class NativeMapping(Protocol):
        """Native mapping capability at the ingress and comparison boundaries."""

        def __len__(self) -> int:
            """Return the number of native entries."""
            ...

        def items(
            self,
        ) -> Iterable[
            tuple[
                str,
                FlextTestsTypesBase.PayloadAtom
                | p.BaseModel
                | FlextTestsProtocolsPayload.NativeSequence
                | FlextTestsProtocolsPayload.NativeMapping
                | None,
            ]
        ]:
            """Read native entries without dumping model leaves."""
            ...

        def __getitem__(
            self,
            key: str,
            /,
        ) -> (
            FlextTestsTypesBase.PayloadAtom
            | p.BaseModel
            | FlextTestsProtocolsPayload.NativeSequence
            | FlextTestsProtocolsPayload.NativeMapping
            | None
        ):
            """Read a native value by key."""
            ...

    type NativeMatchValue = (
        FlextTestsTypesBase.PayloadAtom
        | p.BaseModel
        | p.AttributeProbe
        | FlextTestsProtocolsPayload.NativeSequence
        | FlextTestsProtocolsPayload.NativeMapping
        | None
    )


__all__: list[str] = ["FlextTestsProtocolsPayload"]
