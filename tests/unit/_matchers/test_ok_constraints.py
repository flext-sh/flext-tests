"""Declarative public success-matcher contracts.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping
from copy import deepcopy
from types import UnionType

import tests
from tests import c, p, t, u


class TestsFlextTestsMatchersOkConstraints:
    """Each criterion preserves the successful payload and rejects mismatches."""

    @staticmethod
    @c.Tests.MARK.parametrize(
        ("payload", "criteria"),
        [
            u.Tests.param(["a", "b", "c"], {"has": "a"}, id="has"),
            u.Tests.param(["a", "b", "c"], {"has": ["a", "b"]}, id="has-sequence"),
            u.Tests.param(["a", "b", "c"], {"lacks": "d"}, id="lacks"),
            u.Tests.param(["a", "b", "c"], {"len": 3}, id="length"),
            u.Tests.param(["a", "b", "c"], {"len": (2, 4)}, id="length-range"),
            u.Tests.param(
                {c.ContextScope.USER: {"name": "John", "age": 30}},
                {"deep": {f"{c.ContextScope.USER}.name": "John"}},
                id="deep",
            ),
            u.Tests.param("Hello World", {"starts": "Hello"}, id="starts"),
            u.Tests.param("Hello World", {"ends": "World"}, id="ends"),
            u.Tests.param(
                "test@example.com", {"match": r"^[\w.]+@[\w.]+$"}, id="match"
            ),
            u.Tests.param(42, {"gt": 0}, id="gt"),
            u.Tests.param(42, {"gte": 42}, id="gte"),
            u.Tests.param(42, {"lt": 100}, id="lt"),
            u.Tests.param(42, {"lte": 42}, id="lte"),
            u.Tests.param("test", {"none": False}, id="none"),
            u.Tests.param(["a"], {"empty": False}, id="nonempty"),
            u.Tests.param([], {"empty": True, "len": 0}, id="empty-list"),
            u.Tests.param({}, {"empty": True}, id="empty-mapping"),
            u.Tests.param(0, {"gte": 0, "lte": 0}, id="zero-boundaries"),
        ],
    )
    def test_ok_preserves_payload(
        payload: t.JsonValue,
        criteria: Mapping[str, p.Tests.MatcherOption],
    ) -> None:
        """Validate native criteria without normalizing the successful payload."""
        expected = deepcopy(payload)
        result = tests.r[t.JsonValue].ok(payload)
        missing = c.Tests.MatcherMissing.OMITTED
        actual = tests.tm.ok(
            result, path=None, eq=missing, ne=missing, where=None, **criteria
        )
        tests.tm.that(actual is payload, truth=True)
        tests.tm.that(actual, eq=expected)

    @staticmethod
    @c.Tests.MARK.parametrize(
        ("payload", "criteria"),
        [
            u.Tests.param(42, {"gt": 42}, id="exclusive-lower-bound"),
            u.Tests.param(42, {"gte": 43}, id="below-lower-bound"),
            u.Tests.param(42, {"lt": 42}, id="exclusive-upper-bound"),
            u.Tests.param(42, {"lte": 41}, id="above-upper-bound"),
            u.Tests.param(["a"], {"has": "b"}, id="missing-item"),
            u.Tests.param(["a"], {"lacks": "a"}, id="forbidden-item"),
            u.Tests.param(["a"], {"empty": True}, id="nonempty-as-empty"),
            u.Tests.param([], {"empty": False}, id="empty-as-nonempty"),
            u.Tests.param(["a"], {"len": (2, 4)}, id="outside-length-range"),
            u.Tests.param("test", {"none": True}, id="value-as-none"),
        ],
    )
    def test_ok_rejects_mismatched_criteria(
        payload: t.JsonValue,
        criteria: Mapping[str, p.Tests.MatcherOption],
    ) -> None:
        """Reject violated value constraints even when the result is successful."""
        result = tests.r[t.JsonValue].ok(payload)
        missing = c.Tests.MatcherMissing.OMITTED
        with u.Tests.raises(AssertionError):
            tests.tm.ok(
                result, path=None, eq=missing, ne=missing, where=None, **criteria
            )

    @staticmethod
    @c.Tests.MARK.parametrize(
        "expected_type", [str, str | bytes], ids=["is", "is-tuple"]
    )
    def test_ok_with_type_predicate(expected_type: type[str] | UnionType) -> None:
        """Accept predicates against individual types and unions."""
        payload = "test"
        result = tests.r[str].ok(payload)
        value = tests.tm.ok(
            result, where=lambda value: isinstance(value, expected_type)
        )
        tests.tm.that(value is payload, truth=True)
        tests.tm.that(value, eq="test")

    @staticmethod
    def test_ok_with_where_parameter() -> None:
        """Preserve the value for a true predicate and reject a false predicate."""
        payload = 42
        result = tests.r[int].ok(payload)
        value = tests.tm.ok(
            result, where=lambda value: isinstance(value, int) and value > 0
        )
        tests.tm.that(value is payload, truth=True)
        tests.tm.that(value, eq=42)
        with u.Tests.raises(AssertionError):
            tests.tm.ok(
                result, where=lambda value: isinstance(value, int) and value < 0
            )

    @staticmethod
    def test_ok_with_false_payload() -> None:
        """Retain a false success value and reject equality with true."""
        payload = False
        result = tests.r[bool].ok(payload)
        value = tests.tm.ok(result, eq=False)
        tests.tm.that(value is payload, truth=True)
        tests.tm.that(value, eq=False)
        with u.Tests.raises(AssertionError):
            tests.tm.ok(result, eq=True)

    @staticmethod
    def test_ok_with_missing_deep_predicate_path_fails_cleanly() -> None:
        """Preserve a matching deep value and report a missing predicate path."""
        payload: t.JsonMapping = {c.ContextScope.USER: {"email": "test@example.com"}}
        expected = deepcopy(payload)
        result = tests.r[t.JsonMapping].ok(payload)
        actual = tests.tm.ok(
            result,
            deep={f"{c.ContextScope.USER}.email": lambda value: isinstance(value, str)},
        )
        tests.tm.that(actual is payload, truth=True)
        tests.tm.that(actual, eq=expected)
        with u.Tests.raises(
            AssertionError, match=rf"Path not found: {c.ContextScope.USER}.missing"
        ):
            tests.tm.ok(
                result,
                deep={
                    f"{c.ContextScope.USER}.missing": lambda value: isinstance(
                        value, str
                    )
                },
            )

    @staticmethod
    def test_ok_with_path_parameter() -> None:
        """Return the selected value instead of its parent when a path is given."""
        result = tests.r[t.JsonMapping].ok({c.ContextScope.USER: {"name": "John"}})
        tests.tm.that(
            tests.tm.ok(result, path=f"{c.ContextScope.USER}.name", eq="John"),
            eq="John",
        )
