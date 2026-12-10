"""Models extraction for flext_tests.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from types import MappingProxyType
from typing import Annotated, Self

from flext_cli import m

from flext_tests import p, t


def _entity_payload_default() -> FlextTestsModelsFlextBase.Payload:
    """Late-bound entity default.

    Defined before the mixin so the class body binds the bare name while the
    mixin itself resolves only at instantiation time: annotations stay lazy
    under ``from __future__ import annotations`` and this function's body
    runs after the module is complete. A lambda here would be flattened back
    into an eager attribute reference by the fleet's autofix pass, which
    re-introduces the class-body NameError.

    Returns:
        The resulting `.Payload``.

    """
    return FlextTestsModelsFlextBase.Payload.atom_default()


def _payload_entries_default() -> t.Tests.PayloadEntries[
    FlextTestsModelsFlextBase.Payload
]:
    """Create the empty immutable entries arm at the declaring node type.

    Returns:
        The resulting ``t.Tests.PayloadEntries.Payload]``.

    """
    return MappingProxyType({})


class FlextTestsModelsFlextBase:
    """Canonical namespace owner."""

    class Payload(m.ArbitraryTypesModel):
        """Owned native payload tree.

        Model leaves retain their instance identity.
        """

        kind: Annotated[
            t.Tests.PayloadKind,
            m.Field(frozen=True, description="Native value arm."),
        ]
        atom: Annotated[
            t.Tests.PayloadAtom | t.Port[p.BaseModel] | None,
            m.Field(
                frozen=True,
                description="Native scalar or model instance; never a JSON dump.",
            ),
        ] = None
        items: t.Tests.PayloadItems[FlextTestsModelsFlextBase.Payload] = m.Field(
            default=(),
            frozen=True,
            description="Ordered children; kind retains the source collection.",
        )
        entries: t.Tests.PayloadEntries[FlextTestsModelsFlextBase.Payload] = m.Field(
            default_factory=_payload_entries_default,
            frozen=True,
            description="String-keyed payload children.",
        )

        @m.field_validator("entries", mode="after")
        @classmethod
        def freeze_entries(
            cls,
            value: t.Tests.PayloadEntries[FlextTestsModelsFlextBase.Payload],
        ) -> t.Tests.PayloadEntries[FlextTestsModelsFlextBase.Payload]:
            """Own an immutable copy so caller mutation cannot invalidate the arm.

            Returns:
                The resulting
                    ``t.Tests.PayloadEntries.Payload]``.

            """
            return MappingProxyType(dict(value))

        @m.model_validator(mode="after")
        def validate_arm(self) -> Self:
            """Reject data in fields belonging to a different native value arm.

            Returns:
                The resulting ``Self``.

            Raises:
                ValueError: If an atom payload contains children; if a mapping
                    payload contains an atom or items; or if a collection payload
                    contains an atom or entries.

            """
            if self.kind == "atom":
                if self.items or self.entries:
                    msg = "An atom payload cannot contain children"
                    raise ValueError(msg)
            elif self.kind == "mapping":
                if self.atom is not None or self.items:
                    msg = "A mapping payload cannot contain an atom or items"
                    raise ValueError(msg)
            elif self.atom is not None or self.entries:
                msg = "A collection payload cannot contain an atom or entries"
                raise ValueError(msg)
            return self

        @classmethod
        def atom_default(
            cls,
        ) -> FlextTestsModelsFlextBase.Payload:
            """Build the default atom payload used by entity value defaults.

            Returns:
                The resulting `.Payload``.

            """
            return cls(kind="atom", entries={})

    class Entity(m.Entity):
        """Factory entity class for tests."""

        name: Annotated[str, m.Field(description="Entity display name.")] = ""
        value: Annotated[
            FlextTestsModelsFlextBase.Payload,
            m.Field(description="Arbitrary serializable payload."),
        ] = m.Field(default_factory=_entity_payload_default)

    class Value(m.Value):
        """Factory value object class for tests."""

        data: Annotated[str, m.Field(description="Payload data string.")] = ""
        count: Annotated[int, m.Field(description="Occurrence counter.")] = 0


# The nested models name their outer class, which exists only now: complete
# them while this module is the namespace. Deferred, pydantic resolves them on
# first use through ``sys.modules``, which fails once a caller (pytester's
# module snapshot) has dropped this module.
for _model in (
    FlextTestsModelsFlextBase.Payload,
    FlextTestsModelsFlextBase.Entity,
    FlextTestsModelsFlextBase.Value,
):
    _ = _model.model_rebuild()

__all__: list[str] = ["FlextTestsModelsFlextBase"]
