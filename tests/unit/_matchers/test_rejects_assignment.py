"""Immutability matcher tests: assignment rejection on frozen and enum surfaces.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import enum
import re

import flext_infra
import pytest

import tests
from tests import m


class TestsFlextTestsFrozen(m.BaseModel):
    __test__ = False

    model_config = m.ConfigDict(frozen=True)

    host: str


class TestsFlextTestsMutable(m.BaseModel):
    __test__ = False

    host: str


class TestsFlextTestsPluginType(enum.StrEnum):
    __test__ = False

    EXTRACTORS = "extractors"


class TestsFlextTestsRejectedAssignment:
    """Write-only descriptor target with an identifiable rejection cause."""

    __test__ = False

    def __init__(self, rejection: ValueError) -> None:
        self.rejection = rejection

    def reject(self, _value: str) -> None:
        """Refuse a write while preserving the supplied rejection instance."""
        raise self.rejection

    host = property(fset=reject)


class TestsFlextTestsMatchersRejectsAssignment:
    """Cover ``tm.rejects_assignment`` against real frozen and enum surfaces."""

    @staticmethod
    def test_rejects_assignment_on_frozen_model() -> None:
        """A frozen pydantic model rejects field assignment."""
        tests.tm.rejects_assignment(
            TestsFlextTestsFrozen(host="h"),
            "host",
            "other",
            expected=m.ValidationError,
        )

    @staticmethod
    def test_rejects_assignment_matches_error_text() -> None:
        """The rejection reason is assertable through ``match``."""
        tests.tm.rejects_assignment(
            TestsFlextTestsFrozen(host="h"),
            "host",
            "other",
            expected=m.ValidationError,
            match="frozen_instance",
        )

    @staticmethod
    def test_rejects_assignment_on_enum_member() -> None:
        """Enum members cannot be reassigned through the public class."""
        tests.tm.rejects_assignment(
            TestsFlextTestsPluginType,
            "EXTRACTORS",
            "mutated",
            expected=(AttributeError, TypeError),
        )

    @staticmethod
    def test_rejects_assignment_reports_a_mutable_target() -> None:
        """A target that accepts the assignment fails the test (pytest outcome)."""
        with flext_infra.FlextInfraTestRunner.nodes.raises(pytest.fail.Exception):
            tests.tm.rejects_assignment(
                TestsFlextTestsMutable(host="h"),
                "host",
                "other",
                expected=m.ValidationError,
            )

    @staticmethod
    def test_rejects_assignment_propagates_unexpected_exception_identity() -> None:
        """An unexpected descriptor error escapes without normalization."""
        rejection = ValueError("assignment rejected")

        with flext_infra.FlextInfraTestRunner.nodes.raises(
            ValueError, match=re.escape(str(rejection))
        ) as caught:
            tests.tm.rejects_assignment(
                TestsFlextTestsRejectedAssignment(rejection),
                "host",
                "other",
                expected=TypeError,
            )

        tests.tm.ok(caught.value is rejection)

    @staticmethod
    def test_rejects_assignment_keeps_original_on_regex_mismatch() -> None:
        """A mismatched rejection message keeps the original as its context."""
        rejection = ValueError("assignment rejected")

        with flext_infra.FlextInfraTestRunner.nodes.raises(AssertionError) as caught:
            tests.tm.rejects_assignment(
                TestsFlextTestsRejectedAssignment(rejection),
                "host",
                "other",
                expected=ValueError,
                match="^a different rejection$",
            )

        tests.tm.ok(caught.value.__context__ is rejection)
