"""Measure and judge the lazy-import contract of one package facade.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from flext_tests import c, m, p, t, u


class FlextTestsUtilitiesLazyContract:
    """Probe a package in a clean interpreter and assert ADR-018 blockers 3 and 4."""

    @staticmethod
    def lazy_contract_probe(
        package: str,
        mode: str,
        letter: str = "",
        *,
        timeout: int | None = None,
    ) -> p.Tests.LazyContractReport:
        """Run the stdlib-only probe in a clean child and parse its one report.

        Returns:
            The measured report; a child failure escapes with its cause.

        """
        tests = c.Tests
        request: t.MappingKV[str, str | t.StrSequence] = {
            "package": package,
            "mode": mode,
            "letter": letter,
            "discover_mode": tests.LAZY_CONTRACT_PROBE_DISCOVER,
            "letter_mode": tests.LAZY_CONTRACT_PROBE_LETTER,
            "letter_pattern": tests.LAZY_CONTRACT_FACADE_LETTER_PATTERN,
            "forbidden_modules": tuple(
                tests.LAZY_CONTRACT_FIRST_ACCESS_FORBIDDEN_MODULES,
            ),
            "stand_in_names": tuple(tests.LAZY_CONTRACT_STAND_IN_TYPE_NAMES),
            "allowed_prefixes": tuple(tests.LAZY_CONTRACT_ALLOWED_IMPORT_PREFIXES),
        }
        probe = Path(__file__).resolve().parents[1] / "_fixtures"
        output = u.Cli.run(
            [
                sys.executable,
                "-I",
                str(probe / tests.LAZY_CONTRACT_PROBE_FILE),
                json.dumps(request),
            ],
            timeout=timeout,
        ).unwrap()
        return m.Tests.LazyContractReport.model_validate_json(output.stdout)

    @staticmethod
    def lazy_contract_assert(
        mode: str,
        package: str,
        letter: str,
        report: p.Tests.LazyContractReport,
    ) -> None:
        """Raise on the first violated blocker; return when the contract holds.

        Blocker 3: ``import pkg`` loads no part module and no third-party
        library; the first letter access loads no forbidden library. Blocker 4:
        no stand-in is built and the parts a letter imports are exactly the
        owners it uses (the owner modules and their enclosing packages).

        Raises:
            AssertionError: On the first violated blocker.

        """
        subject = f"{package}.{letter}" if letter else package
        if report.stand_ins_built:
            msg = f"{subject}: {report.stand_ins_built} stand-in(s) built, expected 0"
            raise AssertionError(msg)
        if report.third_party_modules:
            msg = f"{subject}: loads third-party {list(report.third_party_modules)}"
            raise AssertionError(msg)
        if report.forbidden_modules:
            msg = f"{subject}: loads forbidden {list(report.forbidden_modules)}"
            raise AssertionError(msg)
        if mode == c.Tests.LAZY_CONTRACT_PROBE_IMPORT:
            if report.package_modules:
                msg = f"import {package} loads part modules {list(report.package_modules)}"
                raise AssertionError(msg)
            return
        used = {
            ".".join(owner.split(".")[:depth])
            for owner in report.owner_modules
            for depth in range(2, len(owner.split(".")) + 1)
        }
        unused = sorted(set(report.package_modules) - used)
        if unused:
            msg = f"{subject}: imports parts that are not its owners {unused}"
            raise AssertionError(msg)


__all__: list[str] = ["FlextTestsUtilitiesLazyContract"]
