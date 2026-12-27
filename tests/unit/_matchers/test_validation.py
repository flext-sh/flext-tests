"""Private matcher validation test mixins.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Sequence
from copy import deepcopy
from operator import eq
from typing import TYPE_CHECKING

import flext_infra

import tests
from tests import c, p

if TYPE_CHECKING:
    from pathlib import Path


class TestsFlextTestsMatchersNativeTruth:
    """Native truth and assertion-message behavior tests."""

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize("criterion", ["eq", "ne"])
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize("verdict", [True, False])
    def test_value_criteria_use_the_requested_native_operator(
        criterion: str, *, verdict: bool
    ) -> None:
        """Equality and inequality dispatch independently and exactly once."""
        events: list[str] = []

        class Subject:
            def __hash__(self) -> int:
                return hash(type(self))

            def __eq__(self, other: p.AttributeProbe) -> bool:
                events.append("eq")
                return verdict

            def __ne__(self, other: p.AttributeProbe) -> bool:
                events.append("ne")
                return verdict

        subject = Subject()

        def compare() -> None:
            if criterion == "eq":
                tests.tm.that(subject, eq=subject, msg="native comparison failed")
            else:
                tests.tm.that(subject, ne=subject, msg="native comparison failed")

        if verdict:
            compare()
        else:
            with flext_infra.FlextInfraTestRunner.nodes.raises(
                AssertionError, match="native comparison failed"
            ):
                compare()
        tests.tm.that(events, eq=[criterion])

    @staticmethod
    def test_passing_value_criteria_do_not_render_the_subject() -> None:
        """Successful native comparisons and predicates never request a repr."""
        events: list[str] = []

        class Subject:
            def __hash__(self) -> int:
                return hash(type(self))

            def __eq__(self, other: p.AttributeProbe) -> bool:
                events.append("eq")
                return True

            def __ne__(self, other: p.AttributeProbe) -> bool:
                events.append("ne")
                return True

            def __repr__(self) -> str:
                message = "a successful native check must not render its subject"
                raise RuntimeError(message)

        subject = Subject()

        def same_subject(value: Subject) -> bool:
            return value is subject

        tests.tm.that(subject, eq=subject, ne=subject)
        tests.tm.that(subject, where=same_subject)
        tests.tm.that(events, eq=["eq", "ne"])

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "criterion", ["eq", "ne", "where"]
    )
    def test_value_criteria_preserve_the_first_native_exception(
        criterion: str,
    ) -> None:
        """Rendering cannot replace a comparison or predicate's original failure."""
        failure = RuntimeError("original operand failure")

        class Subject:
            def __hash__(self) -> int:
                return hash(type(self))

            def __eq__(self, other: p.AttributeProbe) -> bool:
                raise failure

            def __ne__(self, other: p.AttributeProbe) -> bool:
                raise failure

            def __repr__(self) -> str:
                message = "diagnostic rendering must not precede the operation"
                raise ValueError(message)

        subject = Subject()

        def operation() -> None:
            if criterion == "eq":
                tests.tm.that(subject, eq=subject)
            elif criterion == "ne":
                tests.tm.that(subject, ne=subject)
            else:
                tests.tm.that(subject, where=subject.__eq__)

        with flext_infra.FlextInfraTestRunner.nodes.raises(RuntimeError) as raised:
            operation()
        tests.tm.that(raised.value is failure, truth=True)

    @staticmethod
    def test_bare_boolean_assertion_is_not_a_noop() -> None:
        """A false comparison cannot silently pass after assert migration."""
        tests.tm.that(value=True)
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.that(value=False)
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="comparison failed"
        ):
            tests.tm.that(value=False, msg="comparison failed")
        tests.tm.that(value=False, eq=False)
        tests.tm.that(value=False, truth=False)
        tests.tm.that(value=False, is_=bool)

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize("truth", [True, False])
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "repr_raises", [True, False]
    )
    def test_native_truth_never_formats_the_subject(
        *, truth: bool, repr_raises: bool
    ) -> None:
        """Success and failure evaluate native truth once without representation."""
        events: list[str] = []

        class Subject:
            def __bool__(self) -> bool:
                events.append("bool")
                return truth

            def __repr__(self) -> str:
                events.append("repr")
                if repr_raises:
                    message = "representation must not run"
                    raise ValueError(message)
                return "subject representation"

        subject = Subject()
        result = tests.tm.that(subject, truth=truth)
        tests.tm.that(result, none=True)
        tests.tm.that(events, eq=["bool"])
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError) as raised:
            tests.tm.that(subject, truth=not truth)
        tests.tm.that(raised.value.args, eq=())
        tests.tm.that(events, eq=["bool", "bool"])

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize("truth", [True, False])
    def test_native_truth_preserves_the_original_bool_exception(*, truth: bool) -> None:
        """A failing bool is the first exception, even when representation raises."""
        events: list[str] = []
        failure = RuntimeError("original bool failure")

        class Subject:
            def __bool__(self) -> bool:
                events.append("bool")
                raise failure

            def __repr__(self) -> str:
                events.append("repr")
                message = "unexpected representation failure"
                raise ValueError(message)

        with flext_infra.FlextInfraTestRunner.nodes.raises(RuntimeError) as raised:
            tests.tm.that(Subject(), truth=truth)
        tests.tm.that(raised.value is failure, truth=True)
        tests.tm.that(events, eq=["bool"])

    @staticmethod
    def test_native_truth_preserves_noncomplementary_comparison_operators() -> None:
        """Expression truth keeps independently defined equality and inequality."""
        events: list[str] = []

        class Subject:
            def __hash__(self) -> int:
                return hash(type(self))

            def __eq__(self, other: p.AttributeProbe) -> bool:
                events.append("eq")
                return self is not other

            def __ne__(self, other: p.AttributeProbe) -> bool:
                events.append("ne")
                return self is not other

        left = Subject()
        right = Subject()
        tests.tm.that(left == right, truth=True)
        tests.tm.that(left != right, truth=True)
        tests.tm.that(events, eq=["eq", "ne"])

    @staticmethod
    def test_native_truth_keeps_callable_messages_as_unevaluated_values() -> None:
        """assertion_message is an assertion argument, not a lazy factory API."""
        events: list[str] = []

        def message(value: p.Tests.NativeMatchValue) -> str:
            events.append("message")
            return str(value)

        tests.tm.that(value=True, truth=True, assertion_message=message)
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError) as raised:
            tests.tm.that(value=False, truth=True, assertion_message=message)
        tests.tm.that(raised.value.args[0] is message, truth=True)
        tests.tm.that(events, eq=[])

    @staticmethod
    def test_native_truth_distinguishes_omitted_and_explicit_messages() -> None:
        """Explicit empty/None messages retain their exact AssertionError args."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError) as omitted:
            tests.tm.that(value=False, truth=True)
        tests.tm.that(omitted.value.args, eq=())
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError) as empty:
            tests.tm.that(value=False, truth=True, msg="")
        tests.tm.that(empty.value.args, eq=("",))
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError
        ) as explicit_none:
            tests.tm.that(value=False, truth=True, assertion_message=None)
        tests.tm.that(explicit_none.value.args, eq=(None,))
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError
        ) as explicit_empty:
            tests.tm.that(
                value=False, truth=True, msg="secondary", assertion_message=""
            )
        tests.tm.that(explicit_empty.value.args, eq=("",))

    @staticmethod
    def test_native_truth_preserves_original_collection_semantics() -> None:
        """Truth checks use Python's original subject without payload conversion."""
        tests.tm.that(["value"], truth=True)
        empty: list[str] = []
        tests.tm.that(empty, truth=False)
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.that(empty, truth=True)
        result = tests.r[int].ok(1)
        tests.tm.ok(result, eq=1)
        # Native equality between a Result and a raw scalar is False; the
        # callable form expresses that cross-type comparison without the
        # statically impossible operator usage pyright rejects.
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.that(eq(result, 1), truth=True)

    @staticmethod
    def test_native_truth_evaluates_failure_message_only_on_failure(
        tmp_path: Path,
    ) -> None:
        """A failure message's real file effect never runs on a passing condition."""
        destination = tmp_path / "assertion-message.txt"

        def failure_message() -> str:
            destination.write_text("failure observed", encoding="utf-8")
            return "native assertion message"

        condition = True
        if not condition:
            tests.tm.that(value=False, truth=True, assertion_message=failure_message())
        tests.tm.fail(destination.exists())
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="native assertion message"
        ):
            tests.tm.that(value=False, truth=True, assertion_message=failure_message())
        tests.tm.that(destination.read_text(encoding="utf-8"), eq="failure observed")

    @staticmethod
    def test_native_truth_preserves_message_exception_and_empty_message() -> None:
        """Message failures escape unchanged; an empty message remains empty."""
        denominator = len("")
        with flext_infra.FlextInfraTestRunner.nodes.raises(ZeroDivisionError):
            tests.tm.that(value=False, truth=True, assertion_message=1 / denominator)
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError) as raised:
            tests.tm.that(value=False, truth=True, assertion_message="")
        tests.tm.that(raised.value.args, eq=("",))

    @staticmethod
    def test_native_truth_rejects_payload_criteria_before_evaluation() -> None:
        """Native truth never silently ignores payload-owned matcher constraints."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="cannot be combined"
        ):
            tests.tm.that(1, truth=True, eq=1)
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match="requires the native truth"
        ):
            tests.tm.that(1, assertion_message="unused")


class TestsFlextTestsMatchersValidation(TestsFlextTestsMatchersNativeTruth):
    """Matcher criteria validation tests composed with native truth coverage."""

    @staticmethod
    def test_native_matcher_rejects_undeclared_criteria() -> None:
        """A typed operand never opens the matcher to arbitrary option names."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(tests.m.ValidationError):
            tests.tm.that(1, undeclared_criterion=True)

    @staticmethod
    def test_assert_valid_email_passes() -> None:
        """Test tm.that() with email pattern match."""
        tests.tm.that("test@example.com", match=c.Tests.EMAIL_PATTERN_RE)

    @staticmethod
    def test_assert_valid_email_fails() -> None:
        """Test tm.that() with invalid email."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="Assertion failed"
        ):
            tests.tm.that("invalid-email", match=c.Tests.EMAIL_PATTERN_RE)

    @staticmethod
    def test_assert_valid_email_edge_cases() -> None:
        """Test tm.that() with various email edge cases."""
        valid_emails = ["user.name@domain.co.uk", "test+tag@example.com", "a@b.co"]
        invalid_emails = ["invalid", "@example.com", "test@", "test.example.com"]
        for email in valid_emails:
            tests.tm.that(email, match=c.Tests.EMAIL_PATTERN_RE)
        for email in invalid_emails:
            with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
                tests.tm.that(email, match=c.Tests.EMAIL_PATTERN_RE)

    @staticmethod
    def test_assert_settings_valid_passes() -> None:
        """Test tm.that() with keys parameter for settings validation."""
        settings = {"service_type": "api", "environment": "test", "timeout": 30}
        tests.tm.that(settings, keys=["service_type", "environment", "timeout"])
        tests.tm.that(settings["timeout"], is_=int, gt=0)

    @staticmethod
    def test_assert_settings_valid_missing_required_key() -> None:
        """Test tm.that() with missing required key."""
        settings = {"service_type": "api"}
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="Missing required keys"
        ):
            tests.tm.that(settings, keys=["service_type", "environment", "timeout"])

    @staticmethod
    def test_assert_settings_valid_invalid_timeout() -> None:
        """Test tm.that() with invalid timeout type."""
        settings = {"service_type": "api", "environment": "test", "timeout": "invalid"}
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="Assertion failed"
        ):
            tests.tm.that(settings["timeout"], is_=int, gt=0)

    @staticmethod
    def test_assert_settings_valid_zero_timeout() -> None:
        """Test tm.that() with zero timeout."""
        settings = {"service_type": "api", "environment": "test", "timeout": 0}
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="Value 0 did not satisfy constraints"
        ):
            tests.tm.that(settings["timeout"], is_=int, gt=0)

    @staticmethod
    def test_ok_with_eq_parameter() -> None:
        """Test tm.ok() with eq parameter."""
        result = tests.r[int].ok(42)
        value = tests.tm.ok(result, eq=42)
        tests.tm.that(value, eq=42)

    @staticmethod
    def test_ok_with_eq_parameter_fails() -> None:
        """Test tm.ok() with eq parameter fails when value doesn't match."""
        result = tests.r[int].ok(42)
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.ok(result, eq=43)

    @staticmethod
    def test_ok_with_ne_parameter() -> None:
        """Test tm.ok() with ne parameter."""
        result = tests.r[int].ok(42)
        value = tests.tm.ok(result, ne=43)
        tests.tm.that(value, eq=42)

    @staticmethod
    def test_ok_with_eq_sequence_parameter() -> None:
        """Test tm.ok() with structural sequence equality."""
        result = tests.r[Sequence[str]].ok(["a", "b", "c"])
        value = tests.tm.ok(result, eq=["a", "b", "c"])
        tests.tm.that(value, eq=["a", "b", "c"])

    @staticmethod
    def test_that_with_eq_mapping_parameter() -> None:
        """Test tm.that() with structural mapping equality."""
        payload = {"service": "api", "enabled": True, "retries": 2}
        tests.tm.that(payload, eq={"service": "api", "enabled": True, "retries": 2})

    @staticmethod
    def test_public_matcher_boundary_accepts_supported_value_shapes() -> None:
        values: tuple[tests.t.JsonValue, ...] = (
            "scalar",
            {"service": "api"},
            ["api", "worker"],
            {"services": ["api", {"workers": [1, 2]}]},
        )
        for value in values:
            tests.tm.that(deepcopy(value), eq=value)
            # Bind the result so ok's payload typevar solves from the family
            # subscript instead of the outer matcher's contextual inference.
            result: p.Result[tests.t.JsonValue] = tests.r[tests.t.JsonValue].ok(value)
            tests.tm.that(tests.tm.ok(result), eq=value)

    @staticmethod
    def test_public_matcher_boundary_accepts_approximation() -> None:
        expected = flext_infra.FlextInfraTestRunner.nodes.approx(1.5)
        tests.tm.that(1.5, eq=expected)
        tests.tm.that(tests.tm.ok(tests.r[float].ok(1.5)), eq=expected)

    @staticmethod
    def test_that_with_ne_sequence_parameter_fails() -> None:
        """Test tm.that() with structural sequence inequality failure."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match=r"Expected a value other than \['a', 'b'\]"
        ):
            tests.tm.that(["a", "b"], ne=["a", "b"])
