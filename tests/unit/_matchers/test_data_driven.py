"""Private matcher data driven test mixins.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence

import flext_infra

import tests
from tests import c, p


class TestsFlextTestsMatchersDataDriven:
    """Matcher data driven tests."""

    @staticmethod
    @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
        "value", ["first operand", "different operand"]
    )
    def test_matcher_parameters_resolve_before_public_use(value: str) -> None:
        """Resolve scalar and composed rules on the first public matcher call."""
        mismatched = value.upper()
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            AssertionError, match="mismatched scalar"
        ):
            tests.tm.that(value, eq=mismatched, msg="mismatched scalar")
        tests.tm.that({"value": value}, paths={"value": {"eq": value}})
        tests.tm.that([value], items=[{"eq": value}])
        tests.tm.that({"value": value}, attrs_match={"value": {"eq": value}})
        tests.tm.ok(tests.r[str].ok(value), eq=value)
        tests.tm.ok(
            tests.r[tests.t.JsonMapping].ok({"value": value}),
            paths={"value": {"eq": value}},
        )
        tests.tm.ok(tests.r[Sequence[str]].ok([value]), items=[{"eq": value}])
        tests.tm.ok(
            tests.r[tests.t.JsonMapping].ok({"value": value}),
            attrs_match={"value": {"eq": value}},
        )
        sequence_result = tests.r[Sequence[str]].ok([value])
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.that({"value": value}, paths={"value": {"eq": mismatched}})
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.ok(sequence_result, items=[{"eq": mismatched}])

    @staticmethod
    def test_that_with_paths_data_driven_rules() -> None:
        """Validate multiple dotted paths with a single declarative matcher call."""
        payload: tests.t.JsonMapping = {
            c.ContextScope.USER: {
                "name": "John",
                "age": 33,
                "email": "john@example.com",
            },
            "status": "active",
        }
        paths: Mapping[str | int, p.Tests.MatcherOption] = {
            "user.name": "John",
            "user.age": {"gte": 18, "lt": 120},
            "user.email": {"match": c.Tests.EMAIL_PATTERN_RE},
            "status": {"eq": "active"},
        }
        tests.tm.that(payload, paths=paths)

    @staticmethod
    def test_path_rule_preserves_explicit_none_constraint() -> None:
        payload: tests.t.JsonMapping = {"value": None}

        tests.tm.that(payload, paths={"value": {"eq": None}})
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.that({"value": "present"}, paths={"value": {"eq": None}})

    @staticmethod
    def test_path_rule_accepts_excludes_alias() -> None:
        payload: tests.t.JsonMapping = {"value": "allowed"}

        tests.tm.that(payload, paths={"value": {"excludes": "blocked"}})
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError):
            tests.tm.that(
                {"value": "blocked"}, paths={"value": {"excludes": "blocked"}}
            )

    @staticmethod
    def test_that_with_items_data_driven_rules() -> None:
        """Validate indexed, first/last and all-item rules declaratively."""
        rows: Sequence[str] = ["alpha", "beta", "gamma"]
        items: Mapping[str | int, p.Tests.MatcherOption] = {
            "first": {"starts": "al"},
            1: {"eq": "beta"},
            "last": {"ends": "ma"},
            "all": {"is_": str},
        }
        tests.tm.that(rows, items=items)

    @staticmethod
    def test_item_rules_reject_string_rule_container() -> None:
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            tests.m.ValidationError, match=r"for ThatParams\nitems"
        ) as error:
            tests.tm.that(["alpha"], items="alpha")
        tests.tm.that({item["loc"][0] for item in error.value.errors()}, eq={"items"})

    @staticmethod
    def test_that_with_attrs_match_data_driven_rules() -> None:
        """Validate nested attributes using one declarative attrs_match spec."""

        class Profile:
            def __init__(self) -> None:
                self.name = "Ada"
                self.level = 7

        class User:
            def __init__(self) -> None:
                self.profile = Profile()
                self.active = True

        user = User()
        attrs_match: Mapping[str | int, p.Tests.MatcherOption] = {
            "profile.name": {"eq": "Ada"},
            "profile.level": {"gte": 1, "lte": 10},
            "active": {"eq": True},
        }
        tests.tm.that(user, attrs_match=attrs_match)

    @staticmethod
    def test_ok_with_composed_data_driven_validations() -> None:
        """Validate result payload with path extraction plus composed rules."""

        def is_mapping(data: p.Tests.NativeMatchValue) -> bool:
            return isinstance(data, Mapping)

        result: p.Result[tests.t.JsonMapping] = tests.r[tests.t.JsonMapping].ok({
            "meta": {"version": "v1", c.Aggregation.COUNT: 3},
            "items": ["a", "b"],
        })
        paths: Mapping[str | int, p.Tests.MatcherOption] = {
            "meta.version": {"starts": "v"},
            "meta.count": {"eq": 3},
        }
        value = tests.tm.ok(
            result,
            paths=paths,
            where=is_mapping,
        )
        tests.tm.that(value, is_=dict)
