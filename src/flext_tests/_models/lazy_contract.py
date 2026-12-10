"""Report model one lazy-contract probe publishes to its parent.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import Annotated

from flext_cli import m

from flext_tests import t


class FlextTestsModelsLazyContract:
    """Measured facts of one clean-interpreter lazy-import probe."""

    class LazyContractReport(m.Value):
        """Everything a probe measured, parsed once at the process boundary."""

        facade_letters: Annotated[
            t.StrSequence,
            m.Field(description="Facade letters the package exports (discover mode)."),
        ] = ()
        package_modules: Annotated[
            t.StrSequence,
            m.Field(
                description="Package-owned modules newly loaded by the measured step.",
            ),
        ] = ()
        third_party_modules: Annotated[
            t.StrSequence,
            m.Field(
                description="Top-level non-stdlib, non-FLEXT modules newly loaded.",
            ),
        ] = ()
        forbidden_modules: Annotated[
            t.StrSequence,
            m.Field(description="Configured heavy libraries the step loaded."),
        ] = ()
        owner_modules: Annotated[
            t.StrSequence,
            m.Field(
                description="Package modules owning the accessed facade's MRO classes.",
            ),
        ] = ()
        stand_ins_built: Annotated[
            int,
            m.Field(ge=0, description="Live pre-discovery stand-in instances."),
        ] = 0


__all__: list[str] = ["FlextTestsModelsLazyContract"]
