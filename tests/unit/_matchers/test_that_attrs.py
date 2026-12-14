"""Private matcher that attribute test mixins.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping

import flext_infra

import tests


class TestsFlextTestsMatchersThatAttrs:
    """Matcher that attribute tests."""

    @staticmethod
    def test_that_with_attrs_parameter() -> None:
        """Test tm.that() with attrs parameter."""

        class TestClass:
            def __init__(self) -> None:
                self.attr1 = "value1"
                self.attr2 = "value2"

        obj = TestClass()
        tests.tm.that(obj, attrs=["attr1", "attr2"])

    @staticmethod
    def test_that_with_methods_parameter() -> None:
        """Test tm.that() with methods parameter."""

        class TestClass:
            def method1(self) -> None:
                msg = "Must use unified test helpers per Rule 3.6"
                raise NotImplementedError(msg)

            def method2(self) -> None:
                msg = "Must use unified test helpers per Rule 3.6"
                raise NotImplementedError(msg)

        obj = TestClass()
        tests.tm.that(obj, methods=["method1", "method2"])

    @staticmethod
    def test_that_with_attr_eq_tuple_parameter() -> None:
        """Test tm.that() with attr_eq tuple parameter."""

        class TestClass:
            def __init__(self) -> None:
                self.attr = "value"

        obj = TestClass()
        tests.tm.that(obj, attr_eq=("attr", "value"))

    @staticmethod
    def test_that_with_attr_eq_mapping_parameter() -> None:
        """Test tm.that() with attr_eq mapping parameter."""

        class TestClass:
            def __init__(self) -> None:
                self.attr1 = "value1"
                self.attr2 = "value2"

        obj = TestClass()
        tests.tm.that(obj, attr_eq={"attr1": "value1", "attr2": "value2"})

    @staticmethod
    def test_that_with_ok_parameter() -> None:
        """Test tm.that() with ok parameter for r."""
        result = tests.r[str].ok("success")
        tests.tm.that(result, ok=True)

    @staticmethod
    def test_that_with_error_parameter() -> None:
        """Test tm.that() with error parameter for r."""
        result: tests.p.Result[str] = tests.r[str].fail("error")
        tests.tm.that(result, error="error")

    @staticmethod
    def test_that_with_deep_parameter() -> None:
        """Test tm.that() with deep parameter."""
        data: Mapping[str, tests.t.Tests.TestobjectSerializable] = {
            tests.c.ContextScope.USER: {"name": "John", "age": 30},
        }
        tests.tm.that(data, deep={"user.name": "John"})

    @staticmethod
    def test_that_with_deep_parameter_rejects_mismatch() -> None:
        """A deep literal expectation fails when the value at the path differs."""
        data: Mapping[str, tests.t.Tests.TestobjectSerializable] = {
            tests.c.ContextScope.USER: {"name": "John"},
        }
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="Value mismatch"
        ):
            tests.tm.that(data, deep={"user.name": "Jane"})

    @staticmethod
    def test_that_with_where_parameter() -> None:
        """Test tm.that() with where parameter."""
        tests.tm.that(42, where=lambda value: isinstance(value, int) and value > 0)

    @staticmethod
    def test_that_where_predicate_receives_the_native_value() -> None:
        """A predicate sees the value itself, so a falsy subject fails ``bool``."""
        tests.tm.that(value=True, where=bool)
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="Custom predicate failed"
        ):
            tests.tm.that(value=False, where=bool)

    @staticmethod
    def test_that_presence_checks_accept_any_runtime_object() -> None:
        """none=/is_=/ne=None hold for objects outside the payload vocabulary."""

        class Connection:
            """A runtime handle with no payload representation."""

        conn = Connection()
        tests.tm.that(conn, none=False)
        tests.tm.that(conn, ne=None)
        tests.tm.that(conn, none=False, is_=Connection)
        tests.tm.ok(tests.tm.ok(tests.r[Connection].ok(conn), none=False) is conn)
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="did not satisfy constraints"
        ):
            tests.tm.that(conn, none=True)

    @staticmethod
    def test_that_with_all_alias_parameter() -> None:
        """Test tm.that() with all alias parameter (accepts both all_ and all)."""
        tests.tm.that(["a", "b", "c"], all=str)

    @staticmethod
    def test_that_with_any_alias_parameter() -> None:
        """Test tm.that() with any alias parameter (accepts both any_ and any)."""
        tests.tm.that(["a", 1, "c"], any=int)
