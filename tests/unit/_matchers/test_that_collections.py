"""Private matcher that collection test mixins.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType, SimpleNamespace
from typing import Final

import flext_infra

import tests

_GREATER_THAN_TWO_THRESHOLD: Final[int] = 2


class TestsFlextTestsTypesMatchersThat:
    """Matcher collection, native value and None constraint tests."""

    @staticmethod
    def test_that_with_eq_parameter() -> None:
        """eq= accepts a computed equal value and rejects a different one."""
        tests.tm.that(sum((40, 2)), eq=42)
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="did not satisfy constraints"
        ):
            tests.tm.that(sum((40, 2)), eq=43)

    @staticmethod
    def test_that_mapping_containment_reads_keys_only() -> None:
        """has/lacks on a mapping check its keys without projecting its values."""
        cells = {"Sheet!D8": SimpleNamespace(rule="block"), "Sheet!D15": object()}
        tests.tm.that(cells, has="Sheet!D15", lacks="Sheet!D99")
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.that(cells, has="Sheet!D99")
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.that(cells, lacks="Sheet!D8")

    @staticmethod
    def test_that_with_ne_parameter() -> None:
        """Test tm.that() with ne parameter."""
        tests.tm.that(42, ne=43)

    @staticmethod
    def test_that_with_is_parameter() -> None:
        """Test tm.that() with is_ parameter."""
        tests.tm.that("test", is_=str)

    @staticmethod
    def test_that_with_is_tuple_parameter() -> None:
        """Test tm.that() with is_ tuple parameter."""
        tests.tm.that("test", is_=(str, bytes))

    @staticmethod
    def test_that_with_not_parameter() -> None:
        """Test tm.that() with not_ parameter."""
        tests.tm.that("test", not_=int)

    @staticmethod
    def test_that_with_none_parameter() -> None:
        """Test tm.that() with none parameter."""
        tests.tm.that("test", none=False)
        tests.tm.that(None, none=True)

    @staticmethod
    def test_that_none_false_rejects_none() -> None:
        """none=False narrowing is fail-closed for None values."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="did not satisfy constraints"
        ):
            tests.tm.that(None, none=False)

    @staticmethod
    def test_that_is_type_rejects_none() -> None:
        """is_=type narrowing is fail-closed for None values."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match=r"Expected type .* but got NoneType"
        ):
            tests.tm.that(None, is_=dict)

    @staticmethod
    def test_that_eq_value_rejects_none() -> None:
        """eq=<value> narrowing is fail-closed for None values."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="did not satisfy constraints"
        ):
            tests.tm.that(None, eq="x")

    @staticmethod
    def test_that_eq_none_requires_none() -> None:
        """eq=None asserts the value is None instead of passing silently."""
        absent: Mapping[str, str] = {}
        tests.tm.that(absent.get("missing"), eq=None)
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="did not satisfy constraints"
        ):
            tests.tm.that("x", eq=None)

    @staticmethod
    def test_that_ne_none_requires_value() -> None:
        """ne=None asserts the value is not None instead of passing silently."""
        tests.tm.that("x", ne=None)
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="did not satisfy constraints"
        ):
            tests.tm.that(None, ne=None)

    @staticmethod
    def test_not_none_returns_the_narrowed_value() -> None:
        """not_none returns the original value with its optional removed."""
        value: str | None = "test"
        tests.tm.that(tests.tm.not_none(value), eq="test")

    @staticmethod
    def test_not_none_preserves_generic_collection_identity() -> None:
        """The narrowed collection is the same mutable subject, not a projection."""
        subject: list[str] = []
        value: list[str] | None = subject
        narrowed = tests.tm.not_none(value)
        tests.tm.that(narrowed is subject, truth=True)
        narrowed.append("value")
        tests.tm.that(subject, eq=["value"])

    @staticmethod
    def test_not_none_rejects_none_with_context() -> None:
        """not_none raises the caller-provided assertion context for None."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="missing channel"
        ):
            tests.tm.not_none(None, msg="missing channel")

    @staticmethod
    def test_instance_returns_the_same_narrowed_subject() -> None:
        """Instance returns the original subject narrowed to the declared kind."""
        subject: list[str] = []
        tests.tm.that(tests.tm.instance(subject, list) is subject, truth=True)

    @staticmethod
    def test_instance_rejects_another_kind_with_context() -> None:
        """Instance raises the caller-provided assertion context on a kind mismatch."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="wrong kind"
        ):
            tests.tm.instance("text", int, msg="wrong kind")


class TestsFlextTestsMatchersThatSequences(TestsFlextTestsTypesMatchersThat):
    """Collection criteria composed with type and optional-value checks."""

    @staticmethod
    def test_that_with_empty_parameter() -> None:
        """Test tm.that() with empty parameter."""
        tests.tm.that(["a"], empty=False)
        empty: list[str] = []
        tests.tm.that(empty, empty=True)

    @staticmethod
    def test_that_with_has_parameter() -> None:
        """Test tm.that() with has parameter."""
        tests.tm.that(["a", "b", "c"], has="a")

    @staticmethod
    def test_that_rule_declarations_resolve_at_public_ingress() -> None:
        """Containment and nested rules validate without rebuilding models."""
        subject: Mapping[str, str] = {"entry": "value"}
        tests.tm.that(subject, has="entry", paths={"entry": {"eq": subject["entry"]}})
        tests.tm.that([subject["entry"]], items=[{"eq": subject["entry"]}])
        tests.tm.ok(
            tests.r[Mapping[str, str]].ok(subject),
            paths={"entry": {"eq": subject["entry"]}},
        )
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.that(subject, paths={"entry": {"ne": subject["entry"]}})

    @staticmethod
    def test_payload_default_entries_are_immutable_at_public_ingress() -> None:
        """Omitted entries retain the same immutable contract as explicit entries."""
        defaulted = tests.m.Tests.Payload.model_validate({"kind": "mapping"})
        explicit = tests.m.Tests.Payload.model_validate({
            "kind": "mapping",
            "entries": {},
        })
        tests.tm.that(defaulted.entries, is_=MappingProxyType, empty=True)
        tests.tm.that(explicit.entries, is_=MappingProxyType, empty=True)

    @staticmethod
    def test_that_with_has_parameter_supports_strenum_sets() -> None:
        """Test tm.that() containment with sets of StrEnum values."""
        tests.tm.that(
            {tests.c.Tests.FILE_FORMAT_TEXT, tests.c.Tests.FILE_FORMAT_BIN},
            has=tests.c.Tests.FILE_FORMAT_TEXT,
        )

    @staticmethod
    def test_that_with_has_sequence_parameter() -> None:
        """Test tm.that() with has sequence parameter."""
        tests.tm.that(["a", "b", "c"], has=["a", "b"])

    @staticmethod
    def test_that_with_lacks_parameter() -> None:
        """Test tm.that() with lacks parameter."""
        tests.tm.that(["a", "b", "c"], lacks="d")

    @staticmethod
    def test_that_with_lacks_preserves_whitespace_only_string() -> None:
        """Keep whitespace-only exclusion needles unchanged by model parsing."""
        tests.tm.that("a\n\nb", lacks="\n\n\n\n")

    @staticmethod
    def test_that_with_first_parameter() -> None:
        """Test tm.that() with first parameter."""
        tests.tm.that(["a", "b", "c"], first="a")

    @staticmethod
    def test_that_with_last_parameter() -> None:
        """Test tm.that() with last parameter."""
        tests.tm.that(["a", "b", "c"], last="c")

    @staticmethod
    def test_that_with_all_type_parameter() -> None:
        """Test tm.that() with all_ type parameter."""
        tests.tm.that(["a", "b", "c"], all_=str)

    @staticmethod
    def test_that_with_all_predicate_parameter() -> None:
        """Test tm.that() with all_ predicate parameter."""
        tests.tm.that(
            [1, 2, 3], all_=lambda value: isinstance(value, int) and value > 0
        )

    @staticmethod
    def test_that_with_any_type_parameter() -> None:
        """Test tm.that() with any_ type parameter."""
        tests.tm.that(["a", 1, "c"], any_=int)

    @staticmethod
    def test_that_with_any_predicate_parameter() -> None:
        """Test tm.that() with any_ predicate parameter."""
        tests.tm.that(
            [1, 2, 3],
            any_=lambda value: (
                isinstance(value, int) and value > _GREATER_THAN_TWO_THRESHOLD
            ),
        )

    @staticmethod
    def test_that_with_sorted_parameter() -> None:
        """Test tm.that() with sorted parameter."""
        tests.tm.that([1, 2, 3], sorted=True)

    @staticmethod
    def test_that_with_unique_parameter() -> None:
        """Test tm.that() with unique parameter."""
        tests.tm.that([1, 2, 3], unique=True)


class TestsFlextTestsMatchersThatCollections(
    TestsFlextTestsMatchersThatSequences,
):
    """Mapping criteria composed with collection and type checks."""

    @staticmethod
    def test_that_with_keys_parameter() -> None:
        """Test tm.that() with keys parameter."""
        tests.tm.that({"a": 1, "b": 2}, keys=["a", "b"])

    @staticmethod
    def test_that_with_lacks_keys_parameter() -> None:
        """Test tm.that() with lacks_keys parameter."""
        tests.tm.that({"a": 1}, lacks_keys=["b"])

    @staticmethod
    def test_that_with_values_parameter() -> None:
        """Test tm.that() with values parameter."""
        tests.tm.that({"a": 1, "b": 2}, values=[1, 2])

    @staticmethod
    def test_that_with_kv_tuple_parameter() -> None:
        """Test tm.that() with kv tuple parameter."""
        tests.tm.that({"a": 1}, kv=("a", 1))

    @staticmethod
    def test_that_with_kv_mapping_parameter() -> None:
        """Test tm.that() with kv mapping parameter."""
        tests.tm.that({"a": 1, "b": 2}, kv={"a": 1, "b": 2})
