"""Behavior of the generated lazy-import contract judge and probe.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import pytest

from tests import c, m, u


class TestsFlextTestsLazyContract:
    """The judge fails on each blocker and passes a clean report."""

    PACKAGE = "pkg"

    @classmethod
    def _assert(cls, mode: str, report: m.Tests.LazyContractReport) -> None:
        u.Tests.lazy_contract_assert(mode, cls.PACKAGE, "m", report)

    def test_clean_import_passes(self) -> None:
        self._assert(
            c.Tests.LAZY_CONTRACT_PROBE_IMPORT,
            m.Tests.LazyContractReport(),
        )

    def test_import_loading_a_part_fails(self) -> None:
        report = m.Tests.LazyContractReport(package_modules=("pkg.models",))
        with pytest.raises(AssertionError, match="part modules"):
            self._assert(c.Tests.LAZY_CONTRACT_PROBE_IMPORT, report)

    def test_third_party_load_fails(self) -> None:
        report = m.Tests.LazyContractReport(third_party_modules=("pydantic",))
        with pytest.raises(AssertionError, match="third-party"):
            self._assert(c.Tests.LAZY_CONTRACT_PROBE_IMPORT, report)

    def test_forbidden_library_on_first_access_fails(self) -> None:
        forbidden = tuple(c.Tests.LAZY_CONTRACT_FIRST_ACCESS_FORBIDDEN_MODULES)
        report = m.Tests.LazyContractReport(forbidden_modules=forbidden)
        with pytest.raises(AssertionError, match="forbidden"):
            self._assert(c.Tests.LAZY_CONTRACT_PROBE_LETTER, report)

    def test_stand_in_built_fails(self) -> None:
        report = m.Tests.LazyContractReport(stand_ins_built=1)
        with pytest.raises(AssertionError, match="stand-in"):
            self._assert(c.Tests.LAZY_CONTRACT_PROBE_LETTER, report)

    def test_letter_importing_exactly_its_owners_passes(self) -> None:
        report = m.Tests.LazyContractReport(
            package_modules=("pkg._models", "pkg._models.base", "pkg.models"),
            owner_modules=("pkg._models.base", "pkg.models"),
        )
        self._assert(c.Tests.LAZY_CONTRACT_PROBE_LETTER, report)

    def test_letter_importing_an_unused_part_fails(self) -> None:
        report = m.Tests.LazyContractReport(
            package_modules=("pkg.models", "pkg.settings"),
            owner_modules=("pkg.models",),
        )
        with pytest.raises(AssertionError, match="not its owners"):
            self._assert(c.Tests.LAZY_CONTRACT_PROBE_LETTER, report)
