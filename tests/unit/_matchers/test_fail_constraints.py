"""Declarative public failure-matcher contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping

import tests
from tests import c, p, u


class TestsFlextTestsMatchersFailConstraints:
    """Text criteria preserve the original error and reject mismatches."""

    @staticmethod
    @c.Tests.MARK.parametrize(
        ("message", "criteria", "rejected"),
        [
            u.Tests.param(
                "Database connection failed",
                {"has": "connection"},
                {"has": "unrelated"},
                id="has",
            ),
            u.Tests.param(
                "Database connection failed",
                {"has": ["Database", "connection"]},
                {"has": ["Database", "unrelated"]},
                id="has-sequence",
            ),
            u.Tests.param(
                "Database error", {"lacks": "internal"}, {"lacks": "error"}, id="lacks"
            ),
            u.Tests.param(
                "Error: connection failed",
                {"starts": "Error:"},
                {"starts": "Warning:"},
                id="starts",
            ),
            u.Tests.param(
                "connection failed",
                {"ends": "failed"},
                {"ends": "succeeded"},
                id="ends",
            ),
            u.Tests.param(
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
        with u.Tests.raises(AssertionError):
            tests.tm.fail(result, **rejected)

    @staticmethod
    @c.Tests.MARK.parametrize(
        ("code", "criteria", "rejected"),
        [
            u.Tests.param(
                "VALIDATION", {"code": "VALIDATION"}, {"code": "IO"}, id="code"
            ),
            u.Tests.param(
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
        with u.Tests.raises(AssertionError):
            tests.tm.fail(result, **rejected)

    @staticmethod
    @c.Tests.MARK.parametrize(
        "expected", ["email", "", False, 0], ids=["text", "empty", "false", "zero"]
    )
    def test_fail_data_criteria(*, expected: str | bool | int) -> None:
        """Accept falsy error data and reject a missing field."""
        result = tests.r[str].fail(
            "error", error_data=tests.m.ConfigMap(root={"field": expected})
        )
        tests.tm.that(tests.tm.fail(result, data={"field": expected}), eq="error")
        with u.Tests.raises(AssertionError):
            tests.tm.fail(result, data={"missing": expected})
