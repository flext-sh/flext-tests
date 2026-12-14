"""Private matcher result assertion test mixins.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping
from re import escape

import flext_infra

import tests
from tests import c, m, t


class TestsFlextTestsMatchersBooleanResults:
    """Boolean predicates and falsey result payload behavior."""

    @staticmethod
    def test_boolean_matchers_preserve_values_and_types() -> None:
        """Boolean predicates need no result wrapper and keep their type."""
        ok_value: bool = tests.tm.ok(result=True)
        fail_value: bool = tests.tm.fail(result=False)
        tests.tm.that((ok_value, fail_value), eq=(True, False))
        tests.tm.that(tests.tm.ok(result=True), eq=True)
        tests.tm.that(tests.tm.fail(result=False), eq=False)

    @staticmethod
    def test_boolean_matchers_reject_opposite_states() -> None:
        """The migrated boolean assertions still detect actual failures."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.ok(result=False)
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.fail(result=True)

    @staticmethod
    def test_boolean_matchers_keep_custom_messages() -> None:
        """Predicate failures retain their caller's diagnostic message."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="positive predicate"
        ):
            tests.tm.ok(result=False, msg="positive predicate")
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="negative predicate"
        ):
            tests.tm.fail(result=True, msg="negative predicate")

    @staticmethod
    def test_boolean_matchers_reject_result_only_options() -> None:
        """Dynamic criteria cannot silently turn predicate checks into no-ops."""
        options: Mapping[str, str] = {"has": "error text"}
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="accept only msg"
        ):
            tests.tm.ok(result=True, **options)
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="accept only msg"
        ):
            tests.tm.fail(result=False, **options)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "payload", [False, 0, "", [], {}]
    )
    def test_successful_falsey_payload_is_not_a_failure(payload: t.JsonValue) -> None:
        """Result state, never payload truthiness, determines success."""
        result = tests.r[t.JsonValue].ok(payload)
        tests.tm.that(tests.tm.ok(result) is payload, truth=True)
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="Expected failure but got success"
        ):
            tests.tm.fail(result)

    @staticmethod
    def test_none_is_rejected_by_result_construction_not_the_matcher() -> None:
        """Boolean support does not weaken the result owner's payload contract."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match=escape(c.ERR_RESULT_SUCCESS_PAYLOAD_CANNOT_BE_NONE)
        ):
            tests.r[t.JsonValue].ok(None)

    @staticmethod
    def test_false_payload_accepts_explicit_type_and_predicate_checks() -> None:
        """Successful False values keep result, type, and predicate semantics."""
        result = tests.r[bool].ok(value=False)

        def is_false(value: object) -> bool:
            return value is False

        tests.tm.that(tests.tm.ok(result, is_=bool), eq=False)
        tests.tm.that(tests.tm.ok(result, where=is_false), eq=False)
        tests.tm.that(tests.tm.ok(result, eq=False), eq=False)
        tests.tm.that(tests.tm.ok(result, ne=True), eq=False)


class TestsFlextTestsMatchersResults(TestsFlextTestsMatchersBooleanResults):
    """Typed result and collection assertion tests."""

    @staticmethod
    def test_assert_result_success_passes() -> None:
        """Test tm.ok() with successful result."""
        result: tests.p.Result[str] = tests.r[str].ok("success")
        value: str = tests.tm.ok(result)
        tests.tm.that(value, eq="success")

    @staticmethod
    def test_ok_preserves_generic_result_payload() -> None:
        """The no-matcher overload preserves the producer's payload type."""
        result: tests.p.Result[str] = tests.r[str].ok("success")
        resolved: str = tests.tm.ok(result)
        tests.tm.that(resolved, eq="success")
        tests.tm.that(tests.tm.ok(result), eq="success")
        tests.tm.that(
            tests.tm.ok(
                tests.r[t.JsonMapping].ok({"meta": {"id": "x"}}), path="meta.id"
            ),
            eq="x",
        )

    @staticmethod
    def test_native_matchers_preserve_range_type_and_identity() -> None:
        """Native equality and typed predicates need no payload representation."""
        original = range(2, 9, 2)

        def has_same_step(value: range) -> bool:
            return value is original and value.step == original.step

        def has_same_start(value: range) -> bool:
            return value is original and value.start == original.start

        tests.tm.that(original, eq=range(2, 9, 2), where=has_same_step)
        resolved: range = tests.tm.ok(
            tests.r[range].ok(original), eq=original, where=has_same_start
        )
        tests.tm.that(resolved is original, truth=True)
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.that(original, eq=range(3))

        def has_single_step(value: range) -> bool:
            return value.step == 1

        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.that(original, where=has_single_step)

    @staticmethod
    def test_structural_checks_preserve_original_collection() -> None:
        """Adding structural criteria never changes the success payload type."""
        original = [3, 1, 2]

        def keeps_original_head(values: list[int]) -> bool:
            return values is original and values[0] == original[0]

        resolved: list[int] = tests.tm.ok(
            tests.r[list[int]].ok(original),
            len=3,
            has=1,
            where=keeps_original_head,
        )
        tests.tm.that(resolved is original, truth=True)

    @staticmethod
    def test_ok_preserves_arbitrary_result_payload() -> None:
        """The no-matcher overload accepts payloads outside the matcher union."""

        class Payload(m.BaseModel):
            value: str

        payload = Payload(value="typed")
        result = tests.r[Payload].ok(payload)

        def is_original_payload(value: Payload) -> bool:
            return value is payload and value.value == "typed"

        resolved: Payload = tests.tm.ok(result)
        tests.tm.that(resolved, eq=payload)
        checked: Payload = tests.tm.ok(result, eq=payload, where=is_original_payload)
        tests.tm.that(checked is payload, truth=True)

    @staticmethod
    def test_assert_result_success_fails() -> None:
        """Test tm.ok() with failed result."""
        result: tests.p.Result[str] = tests.r[str].fail("error")
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="Expected success but got failure"
        ):
            tests.tm.ok(result)

    @staticmethod
    def test_assert_result_success_custom_message() -> None:
        """Test tm.ok() with custom error message."""
        result: tests.p.Result[str] = tests.r[str].fail("error")
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="Custom message"
        ):
            tests.tm.ok(result, msg="Custom message")

    @staticmethod
    def test_assert_result_failure_passes() -> None:
        """Test tm.fail() with failed result."""
        result: tests.p.Result[str] = tests.r[str].fail("error")
        error = tests.tm.fail(result)
        tests.tm.that(error, eq="error")

    @staticmethod
    def test_assert_result_failure_fails() -> None:
        """Test tm.fail() with successful result."""
        result = tests.r[str].ok("success")
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="Expected failure but got success"
        ):
            tests.tm.fail(result)

    @staticmethod
    def test_assert_result_failure_with_expected_error() -> None:
        """Test tm.fail() with expected error substring."""
        result: tests.p.Result[str] = tests.r[str].fail("Database connection failed")
        error = tests.tm.fail(result, contains="connection")
        tests.tm.that(error, has="connection")

    @staticmethod
    def test_assert_result_failure_expected_error_not_found() -> None:
        """Test tm.fail() when expected error substring not found."""
        result: tests.p.Result[str] = tests.r[str].fail("Database error")
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match=r"Expected.*to contain 'connection'"
        ):
            tests.tm.fail(result, contains="connection")

    @staticmethod
    def test_assert_dict_contains_passes() -> None:
        """Test tm.that() with contains parameter for dict."""
        data = {"key1": "value1", "key2": "value2"}
        expected = {"key1": "value1"}
        tests.tm.that(data, kv=expected)

    @staticmethod
    def test_assert_dict_contains_missing_key() -> None:
        """Test tm.that() with missing key."""
        data = {"key1": "value1"}
        expected = {"key2": "value2"}
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="Key 'key2' not found in mapping"
        ):
            tests.tm.that(data, kv=expected)

    @staticmethod
    def test_assert_dict_contains_wrong_value() -> None:
        """Test tm.that() with wrong value."""
        data = {"key1": "value1"}
        expected = {"key1": "wrong_value"}
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError,
            match="expected 'wrong_value', got 'value1'",
        ):
            tests.tm.that(data, kv=expected)

    @staticmethod
    def test_assert_list_contains_passes() -> None:
        """Test tm.that() with has parameter for list."""
        items = ["item1", "item2", "item3"]
        tests.tm.that(items, has="item2")

    @staticmethod
    def test_assert_list_contains_missing_item() -> None:
        """Test tm.that() with item not in list."""
        items = ["item1", "item2"]
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match=r"Expected.*to contain 'item3'"
        ):
            tests.tm.that(items, has="item3")
