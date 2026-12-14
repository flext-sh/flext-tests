"""Declarative public failure-matcher contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping

import flext_infra

import tests
from tests import p


class TestsFlextTestsMatchersFailConstraints:
    """Text criteria preserve the original error and reject mismatches."""

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("message", "criteria", "rejected"),
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                "Database connection failed",
                {"has": "connection"},
                {"has": "unrelated"},
                id="has",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                "Database connection failed",
                {"has": ["Database", "connection"]},
                {"has": ["Database", "unrelated"]},
                id="has-sequence",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                "Database error", {"lacks": "internal"}, {"lacks": "error"}, id="lacks"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                "Error: connection failed",
                {"starts": "Error:"},
                {"starts": "Warning:"},
                id="starts",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                "connection failed",
                {"ends": "failed"},
                {"ends": "succeeded"},
                id="ends",
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                "Error: 404",
                {"match": r"Error: \d+"},
                {"match": r"Error: [a-z]+"},
                id="match",
            ),
        ],
    )
    def test_fail_text_criteria(
        message: str,
        criteria: Mapping[str, p.Tests.MatcherOption],
        rejected: Mapping[str, p.Tests.MatcherOption],
    ) -> None:
        """Accept matching text constraints and reject mismatches on the same error."""
        result = tests.r[str].fail(message)
        tests.tm.that(tests.tm.fail(result, **criteria), eq=message)
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.fail(result, **rejected)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        ("code", "criteria", "rejected"),
        [
            flext_infra.FlextInfraTestRunner.nodes.param(
                "VALIDATION", {"code": "VALIDATION"}, {"code": "IO"}, id="code"
            ),
            flext_infra.FlextInfraTestRunner.nodes.param(
                "VALIDATION_ERROR",
                {"code_has": "VALIDATION"},
                {"code_has": "NETWORK"},
                id="code-has",
            ),
        ],
    )
    def test_fail_code_criteria(
        code: str,
        criteria: Mapping[str, p.Tests.MatcherOption],
        rejected: Mapping[str, p.Tests.MatcherOption],
    ) -> None:
        """Check the result's public error code against matching and wrong criteria."""
        result = tests.r[str].fail("error", error_code=code)
        tests.tm.that(tests.tm.fail(result, **criteria), eq="error")
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.fail(result, **rejected)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "expected", ["email", "", False, 0], ids=["text", "empty", "false", "zero"]
    )
    def test_fail_data_criteria(*, expected: str | bool | int) -> None:
        """Accept falsy error data and reject a missing field."""
        result = tests.r[str].fail(
            "error", error_data=tests.m.ConfigMap(root={"field": expected})
        )
        tests.tm.that(tests.tm.fail(result, data={"field": expected}), eq="error")
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.fail(result, data={"missing": expected})
