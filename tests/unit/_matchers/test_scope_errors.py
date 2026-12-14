"""Private matcher scope and error test mixins.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import os

import flext_infra

import tests


class TestsFlextTestsMatchersScopeErrors:
    """Matcher scope and error tests."""

    @staticmethod
    def test_reject_preserves_an_argumentless_assertion() -> None:
        """An unconditional matcher failure keeps native assertion arguments."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError) as failure:
            tests.tm.reject()
        tests.tm.that(failure.value.args, eq=())

    @staticmethod
    def test_reject_preserves_the_message_object() -> None:
        """Messages stay native objects rather than eagerly formatted strings."""
        message = ["native", "message"]
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError) as failure:
            tests.tm.reject(message)
        tests.tm.that(len(failure.value.args), eq=1)
        tests.tm.that(failure.value.args[0] is message, truth=True)

    @staticmethod
    def test_reject_keeps_guard_narrowing_and_lazy_message() -> None:
        """A failed guard exits once and only then evaluates its message."""
        events: list[str] = []

        def explain() -> list[str]:
            events.append("message")
            return events

        def guarded(value: str | None) -> str:
            if value is None:
                return tests.tm.reject(explain())
            return value

        tests.tm.that(guarded("valid"), eq="valid")
        tests.tm.that(events, eq=[])
        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError) as failure:
            guarded(None)
        tests.tm.that(events, eq=["message"])
        tests.tm.that(failure.value.args[0] is events, truth=True)

    @staticmethod
    def test_check_returns_chain() -> None:
        """tm.check() chains assertions over the result it was given."""
        result = tests.r[int].ok(42)
        chain: tests.p.Tests.Chain[int] = tests.tm.check(result)
        tests.tm.ok(chain.result is result)

    @staticmethod
    def test_scope_with_settings() -> None:
        """Test tm.scope() with settings parameter."""
        with tests.tm.scope(settings={"debug": True}) as scope:
            tests.tm.ok(scope.settings["debug"] is True)

    @staticmethod
    def test_scope_with_container() -> None:
        """Test tm.scope() with container parameter."""
        mock_service = "test_service_value"
        with tests.tm.scope(container={"service": mock_service}) as scope:
            tests.tm.that(scope.container["service"], eq=mock_service)

    @staticmethod
    def test_scope_with_context() -> None:
        """Test tm.scope() with context parameter."""
        with tests.tm.scope(context={tests.c.ContextKey.USER_ID: 123}) as scope:
            tests.tm.that(scope.context[tests.c.ContextKey.USER_ID], eq=123)

    @staticmethod
    def test_scope_applies_removes_and_restores_real_environment() -> None:
        """Environment scope restores both overridden and removed names."""
        present_key = "FLEXT_TEST_SCOPE_PRESENT"
        removed_key = "FLEXT_TEST_SCOPE_REMOVED"
        with tests.tm.scope(env={removed_key: "outer"}):
            with tests.tm.scope(
                env={present_key: "inner"}, remove_env_keys=(removed_key,)
            ):
                tests.tm.that(os.environ[present_key], eq="inner")
                tests.tm.fail(removed_key in os.environ)
            tests.tm.that(os.environ[removed_key], eq="outer")
            tests.tm.fail(present_key in os.environ)

    @staticmethod
    def test_ok_invalid_parameter_type() -> None:
        """tm.ok() rejects an invalid criterion, naming the offending field."""
        result = tests.r[int].ok(42)
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            tests.m.ValidationError, match=r"for ThatParams\nlen"
        ) as error:
            tests.tm.ok(result, len="invalid")
        tests.tm.that({item["loc"][0] for item in error.value.errors()}, eq={"len"})

    @staticmethod
    def test_fail_invalid_parameter_type() -> None:
        """tm.fail() rejects an invalid criterion, naming the offending field."""
        result: tests.p.Result[str] = tests.r[str].fail("error")
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            tests.m.ValidationError, match=r"for FailParams\ncode"
        ) as error:
            tests.tm.fail(result, code=123)
        tests.tm.that({item["loc"][0] for item in error.value.errors()}, eq={"code"})

    @staticmethod
    def test_that_invalid_parameter_type() -> None:
        """tm.that() rejects an invalid criterion, naming the offending field."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(
            tests.m.ValidationError, match=r"for ThatParams\nlen"
        ) as error:
            tests.tm.that([1, 2, 3], len="invalid")
        tests.tm.that({item["loc"][0] for item in error.value.errors()}, eq={"len"})

    @staticmethod
    def test_scope_invalid_parameter_type() -> None:
        """Invalid scope input preserves Pydantic's structured validation error."""
        with (
            flext_infra.FlextInfraTestRunner.nodes.raises(
                tests.c.ValidationError
            ) as error,
            tests.tm.scope(env="invalid"),
        ):
            pass
        tests.tm.that({item["loc"][0] for item in error.value.errors()}, eq={"env"})
