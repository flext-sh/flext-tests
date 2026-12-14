"""Containment checks over native projections of owned matcher payloads.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping

import flext_tests
from flext_tests import _utilities, p
from flext_tests._utilities import _matchers


class FlextTestsUtilitiesMatchersContainment:
    """Shared has/lacks checks with preserved model and binary leaves."""

    @staticmethod
    def check_has_lacks(
        value: p.AttributeProbe,
        has: p.AttributeProbe | None,
        lacks: p.AttributeProbe | None,
        msg: str | None,
        *,
        as_str: bool = False,
    ) -> None:
        """Validate containment without converting native values to text."""
        # A mapping answers membership by its keys alone, so its values stay
        # native and never need a payload projection.
        target = (
            value
            if isinstance(value, Mapping) and not as_str
            else _utilities.FlextTestsUtilitiesPayload.to_match_value(
                _utilities.FlextTestsUtilitiesPayload.to_payload(value),
            )
        )
        for expectation, required in ((has, True), (lacks, False)):
            if expectation is None:
                continue
            operand = _utilities.FlextTestsUtilitiesPayload.to_payload(
                expectation,
            )
            items = (
                operand.items
                if operand.kind in {flext_tests.c.Action.LIST, "tuple"}
                else (operand,)
            )
            for item in items:
                expected = _utilities.FlextTestsUtilitiesPayload.to_match_value(
                    item,
                )
                if as_str:
                    present = str(expected) in str(target)
                elif isinstance(target, p.Tests.NativeMapping):
                    present = isinstance(expected, str) and any(
                        entry[0] == expected for entry in target.items()
                    )
                elif isinstance(target, str):
                    present = str(expected) in target
                elif isinstance(target, bytes):
                    present = isinstance(expected, bytes) and expected in target
                elif isinstance(target, p.Tests.NativeSequence):
                    present = any(candidate == expected for candidate in target)
                else:
                    (
                        _matchers.FlextTestsUtilitiesMatchersAssertions
                    ).raise_match_assertion(
                        flext_tests.c.Tests.ERR_CONTAINS_FAILED
                        if required
                        else flext_tests.c.Tests.ERR_LACKS_FAILED,
                        msg=msg,
                        container=target,
                        item=expected,
                    )
                if present is not required:
                    (
                        _matchers.FlextTestsUtilitiesMatchersAssertions
                    ).raise_match_assertion(
                        flext_tests.c.Tests.ERR_CONTAINS_FAILED
                        if required
                        else flext_tests.c.Tests.ERR_LACKS_FAILED,
                        msg=msg,
                        container=target,
                        item=expected,
                    )


__all__: list[str] = ["FlextTestsUtilitiesMatchersContainment"]
