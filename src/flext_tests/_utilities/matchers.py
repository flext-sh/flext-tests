# AUTO-GENERATED FILE — Regenerate with: make check
"""Test matchers and assertions for FLEXT ecosystem tests.

Provides unified assertion API with powerful generalist methods.
Short alias: tm (test matchers)

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT

"""

from __future__ import annotations

from typing import TYPE_CHECKING, overload

from flext_tests import c

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence
    from contextlib import AbstractContextManager
    from typing import Never, TypeAliasType

    from flext_tests import p, t


class _FlextTestsUtilitiesMatchersAssertions:
    """Calls to ``FlextTestsUtilitiesMatchersAssertions``."""

    @staticmethod
    def assert_len_match(
        *,
        payload: p.Tests.Payload,
        length_spec: int | tuple[int, ...],
        msg: str | None,
    ) -> None:
        """Raise AssertionError if ``payload`` length doesn't match ``length_spec``.

        The part documents the rest.

        """
        from flext_tests._utilities._matchers import (
            FlextTestsUtilitiesMatchersAssertions,
        )

        part = FlextTestsUtilitiesMatchersAssertions
        part.assert_len_match(payload=payload, length_spec=length_spec, msg=msg)

    @staticmethod
    def raise_match_assertion(
        template: str,
        *,
        msg: str | None,
        container: p.AttributeProbe,
        item: p.AttributeProbe,
    ) -> Never:
        """Raise AssertionError with ``msg`` or formatted ``template``.

        Returns:
            The result of the part.

        """
        from flext_tests._utilities._matchers import (
            FlextTestsUtilitiesMatchersAssertions,
        )

        part = FlextTestsUtilitiesMatchersAssertions
        return part.raise_match_assertion(
            template, msg=msg, container=container, item=item
        )

    @staticmethod
    def reject(*args: p.GuardInput) -> Never:
        """Stop a failed native guard without coercing its assertion arguments.

        Returns:
            The result of the part.

        """
        from flext_tests._utilities._matchers import (
            FlextTestsUtilitiesMatchersAssertions,
        )

        part = FlextTestsUtilitiesMatchersAssertions
        return part.reject(*args)


class _FlextTestsUtilitiesMatchersContainment:
    """Calls to ``FlextTestsUtilitiesMatchersContainment``."""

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
        from flext_tests._utilities._matchers import (
            FlextTestsUtilitiesMatchersContainment,
        )

        part = FlextTestsUtilitiesMatchersContainment
        part.check_has_lacks(value, has, lacks, msg, as_str=as_str)


class _FlextTestsUtilitiesMatchersImmutability:
    """Calls to ``FlextTestsUtilitiesMatchersImmutability``."""

    @staticmethod
    def rejects_assignment(
        target: p.AttributeProbe,
        field: str,
        value: p.AttributeProbe,
        *,
        expected: type[BaseException] | tuple[type[BaseException], ...],
        match: str | None = None,
    ) -> None:
        """Assert assigning ``value`` to ``field`` on ``target`` is rejected.

        The part documents the rest.

        """
        from flext_tests._utilities._matchers import (
            FlextTestsUtilitiesMatchersImmutability,
        )

        part = FlextTestsUtilitiesMatchersImmutability
        part.rejects_assignment(target, field, value, expected=expected, match=match)


class _FlextTestsUtilitiesMatchersResult:
    """Calls to ``FlextTestsUtilitiesMatchersResult``."""

    @staticmethod
    def check[TResult](result: p.Result[TResult]) -> p.Tests.Chain[TResult]:
        """Start chained assertions on result.

        Returns:
            The result of the part.

        """
        from flext_tests._utilities._matchers import FlextTestsUtilitiesMatchersResult

        part = FlextTestsUtilitiesMatchersResult
        return part.check(result)

    @staticmethod
    @overload
    def fail(result: t.StrictBool, *, msg: str | None = None) -> bool: ...

    @staticmethod
    @overload
    def fail[TResult](
        result: p.ResultView[TResult], **kwargs: p.AttributeProbe
    ) -> str: ...

    @staticmethod
    @overload
    def fail[TResult](
        result: p.ResultView[TResult] | t.StrictBool,
        **kwargs: p.AttributeProbe,
    ) -> str | bool: ...

    @staticmethod
    def fail[TResult](
        result: p.ResultView[TResult] | t.StrictBool,
        **kwargs: p.AttributeProbe,
    ) -> str | bool:
        """Require a false boolean or validate a failed result's error.

        Returns:
            The result of the part.

        """
        from flext_tests._utilities._matchers import FlextTestsUtilitiesMatchersResult

        part = FlextTestsUtilitiesMatchersResult
        return part.fail(result, **kwargs)

    @staticmethod
    def fail_code[TResult](
        result: p.ResultView[TResult],
        params: p.Tests.FailParams,
    ) -> None:
        """Validate error code constraints.

        The part documents the rest.

        """
        from flext_tests._utilities._matchers import FlextTestsUtilitiesMatchersResult

        part = FlextTestsUtilitiesMatchersResult
        part.fail_code(result, params)

    @staticmethod
    def fail_data[TResult](
        result: p.ResultView[TResult],
        params: p.Tests.FailParams,
    ) -> None:
        """Validate structured error data constraints.

        The part documents the rest.

        """
        from flext_tests._utilities._matchers import FlextTestsUtilitiesMatchersResult

        part = FlextTestsUtilitiesMatchersResult
        part.fail_data(result, params)

    @staticmethod
    @overload
    def ok(result: t.StrictBool, *, msg: str | None = None) -> bool: ...

    @staticmethod
    @overload
    def ok[TResult](
        result: p.ResultView[TResult],
        *,
        path: None = None,
        eq: TResult
        | p.Tests.ApproxLike
        | TypeAliasType
        | c.Tests.MatcherMissing = c.Tests.MatcherMissing.OMITTED,
        ne: TResult
        | p.Tests.ApproxLike
        | TypeAliasType
        | c.Tests.MatcherMissing = c.Tests.MatcherMissing.OMITTED,
        where: Callable[[TResult], bool] | None = None,
        **kwargs: p.Tests.MatcherOption,
    ) -> TResult: ...

    @staticmethod
    @overload
    def ok[TResult](
        result: p.ResultView[TResult],
        *,
        path: t.Tests.PathSpec,
        eq: p.Tests.NativeMatchValue
        | p.Tests.ApproxLike
        | TypeAliasType
        | c.Tests.MatcherMissing = c.Tests.MatcherMissing.OMITTED,
        ne: p.Tests.NativeMatchValue
        | p.Tests.ApproxLike
        | TypeAliasType
        | c.Tests.MatcherMissing = c.Tests.MatcherMissing.OMITTED,
        where: Callable[[TResult], bool] | None = None,
        **kwargs: p.Tests.MatcherOption,
    ) -> p.Tests.NativeMatchValue: ...

    @staticmethod
    @overload
    def ok[TResult](
        result: p.ResultView[TResult] | t.StrictBool,
        *,
        path: t.Tests.PathSpec | None = None,
        eq: TResult
        | p.Tests.NativeMatchValue
        | p.Tests.ApproxLike
        | TypeAliasType
        | c.Tests.MatcherMissing = c.Tests.MatcherMissing.OMITTED,
        ne: TResult
        | p.Tests.NativeMatchValue
        | p.Tests.ApproxLike
        | TypeAliasType
        | c.Tests.MatcherMissing = c.Tests.MatcherMissing.OMITTED,
        where: Callable[[TResult], bool] | None = None,
        **kwargs: p.Tests.MatcherOption,
    ) -> TResult | p.Tests.NativeMatchValue | bool: ...

    @staticmethod
    def ok[TResult](
        result: p.ResultView[TResult] | t.StrictBool,
        *,
        path: t.Tests.PathSpec | None = None,
        eq: TResult
        | p.Tests.NativeMatchValue
        | p.Tests.ApproxLike
        | TypeAliasType
        | c.Tests.MatcherMissing = c.Tests.MatcherMissing.OMITTED,
        ne: TResult
        | p.Tests.NativeMatchValue
        | p.Tests.ApproxLike
        | TypeAliasType
        | c.Tests.MatcherMissing = c.Tests.MatcherMissing.OMITTED,
        where: Callable[[TResult], bool] | None = None,
        **kwargs: p.Tests.MatcherOption,
    ) -> TResult | p.Tests.NativeMatchValue | bool:
        """Require a true boolean or validate a successful result's value.

        Returns:
            The result of the part.

        """
        from flext_tests._utilities._matchers import FlextTestsUtilitiesMatchersResult

        part = FlextTestsUtilitiesMatchersResult
        return part.ok(result, path=path, eq=eq, ne=ne, where=where, **kwargs)


class _FlextTestsUtilitiesMatchersScope:
    """Calls to ``FlextTestsUtilitiesMatchersScope``."""

    @staticmethod
    def scope(
        **kwargs: t.Tests.TestobjectSerializable
        | Mapping[str, t.Tests.TestobjectSerializable]
        | Sequence[str]
        | t.Tests.CleanupSpec
        | t.Tests.EnvironmentSpec,
    ) -> AbstractContextManager[p.Tests.TestScope]:
        """Enhanced isolated test execution scope.

        Returns:
            The result of the part.

        """
        from flext_tests._utilities._matchers import FlextTestsUtilitiesMatchersScope

        part = FlextTestsUtilitiesMatchersScope
        return part.scope(**kwargs)


class _FlextTestsUtilitiesMatchersThat:
    """Calls to ``FlextTestsUtilitiesMatchersThat``."""

    @staticmethod
    def apply_attribute_rules(
        subject: p.AttributeProbe,
        rules: Mapping[str, p.Tests.MatchRule[p.AttributeProbe]],
        *,
        inherited_msg: str | None = None,
    ) -> None:
        from flext_tests._utilities._matchers import FlextTestsUtilitiesMatchersThat

        part = FlextTestsUtilitiesMatchersThat
        part.apply_attribute_rules(subject, rules, inherited_msg=inherited_msg)

    @staticmethod
    def apply_item_rules(
        subject: p.Tests.Payload,
        rules: Sequence[p.Tests.MatchRule] | Mapping[str | int, p.Tests.MatchRule],
        *,
        inherited_msg: str | None = None,
    ) -> None:
        from flext_tests._utilities._matchers import FlextTestsUtilitiesMatchersThat

        part = FlextTestsUtilitiesMatchersThat
        part.apply_item_rules(subject, rules, inherited_msg=inherited_msg)

    @staticmethod
    def apply_path_rules(
        subject: p.Tests.Payload,
        rules: Mapping[str, p.Tests.MatchRule],
        *,
        inherited_msg: str | None = None,
    ) -> None:
        from flext_tests._utilities._matchers import FlextTestsUtilitiesMatchersThat

        part = FlextTestsUtilitiesMatchersThat
        part.apply_path_rules(subject, rules, inherited_msg=inherited_msg)

    @staticmethod
    def instance[T](
        value: p.AttributeProbe, kind: type[T], *, msg: str | None = None
    ) -> T:
        """Assert and return ``value`` narrowed to ``kind`` without copying it.

        Returns:
            The result of the part.

        """
        from flext_tests._utilities._matchers import FlextTestsUtilitiesMatchersThat

        part = FlextTestsUtilitiesMatchersThat
        return part.instance(value, kind, msg=msg)

    @staticmethod
    def not_none[T](value: T | None, *, msg: str | None = None) -> T:
        """Assert and return a non-None value without changing identity.

        Returns:
            The result of the part.

        """
        from flext_tests._utilities._matchers import FlextTestsUtilitiesMatchersThat

        part = FlextTestsUtilitiesMatchersThat
        return part.not_none(value, msg=msg)

    @staticmethod
    def that[SubjectT, ExpectedT](
        value: SubjectT,
        *,
        eq: ExpectedT
        | p.Tests.ApproxLike
        | TypeAliasType
        | c.Tests.MatcherMissing = c.Tests.MatcherMissing.OMITTED,
        ne: ExpectedT
        | p.Tests.ApproxLike
        | TypeAliasType
        | c.Tests.MatcherMissing = c.Tests.MatcherMissing.OMITTED,
        where: Callable[[SubjectT], bool] | None = None,
        **kwargs: p.Tests.MatcherOption,
    ) -> None:
        """Assert native operands, defaulting bare boolean subjects to True.

        The part documents the rest.

        """
        from flext_tests._utilities._matchers import FlextTestsUtilitiesMatchersThat

        part = FlextTestsUtilitiesMatchersThat
        part.that(value, eq=eq, ne=ne, where=where, **kwargs)


class _FlextTestsUtilitiesMatchersTypeguards:
    """Calls to ``FlextTestsUtilitiesMatchersTypeguards``."""

    @staticmethod
    def assert_scalar_match(
        payload: p.Tests.Payload,
        params: p.Tests.ThatParams,
    ) -> None:
        """Apply the canonical finite scalar guard to the native projection.

        The part documents the rest.

        """
        from flext_tests._utilities._matchers import (
            FlextTestsUtilitiesMatchersTypeguards,
        )

        part = FlextTestsUtilitiesMatchersTypeguards
        part.assert_scalar_match(payload, params)


class FlextTestsUtilitiesMatchers(
    _FlextTestsUtilitiesMatchersAssertions,
    _FlextTestsUtilitiesMatchersContainment,
    _FlextTestsUtilitiesMatchersImmutability,
    _FlextTestsUtilitiesMatchersResult,
    _FlextTestsUtilitiesMatchersScope,
    _FlextTestsUtilitiesMatchersThat,
    _FlextTestsUtilitiesMatchersTypeguards,
):
    """Namespace for test matcher utilities used in flext-tests."""


__all__: list[str] = ["FlextTestsUtilitiesMatchers"]
