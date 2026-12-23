"""Namespace-token derivation tests (T3, bead flext-ht1t9.5).

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import random
import re
from typing import TYPE_CHECKING, Final

import flext_infra

import tests
from tests import p, u

if TYPE_CHECKING:
    from pathlib import Path

    from tests import t


NAMESPACE_SEED_COUNT: Final[int] = 100
NAMESPACE_TOKENS_PER_SEED: Final[int] = 100
EXPECTED_UNIQUE_TOKENS: Final[int] = NAMESPACE_SEED_COUNT * NAMESPACE_TOKENS_PER_SEED


class TestsFlextTestsNamespace:
    """Public contract of u.Tests.namespace and the canonical fixtures."""

    @staticmethod
    def test_token_matches_the_declared_pattern(tmp_path: Path) -> None:
        """Tokens are 23 lowercase chars starting with a letter."""
        namespace = u.Tests.namespace(
            worker_id="w1",
            testrun_uid="run-1",
            checkout_root=tmp_path,
        )
        tm_match = re.match(tests.c.Tests.NAMESPACE_ID_PATTERN, namespace.token)
        tests.tm.that(tm_match, none=False)

    @staticmethod
    def test_model_rejects_wrong_shape(tmp_path: Path) -> None:
        """The model pattern rejects uppercase or short tokens."""
        # Synthetic concat: S105 lexical trigger on the arg names, not secrets.
        invalid_subject = "UPPER-not-validated-1"
        run_label = "run-id"
        with flext_infra.FlextInfraTestRunner.nodes.raises(ValueError, match="token"):
            tests.m.Tests.TestNamespace(
                token=invalid_subject,
                run_token=run_label,
                worker="w",
                checkout="abcdef01",
                issued_at_ns=1,
                root=str(tmp_path),
            )

    @staticmethod
    def test_ten_thousand_tokens_stay_unique(tmp_path: Path) -> None:
        """10k derivations across reseeds never collide (T3 acceptance)."""
        seen: set[str] = set()
        for seed in range(NAMESPACE_SEED_COUNT):
            random.seed(seed)
            for _ in range(NAMESPACE_TOKENS_PER_SEED):
                namespace = u.Tests.namespace(
                    worker_id=f"w{seed % 7}",
                    testrun_uid=f"run-{seed}",
                    checkout_root=tmp_path,
                )
                tests.tm.fail(namespace.token in seen)
                seen.add(namespace.token)
        tests.tm.that(len(seen), eq=EXPECTED_UNIQUE_TOKENS)

    @staticmethod
    def test_worker_change_changes_the_token(tmp_path: Path) -> None:
        """Two workers on the same run derive different tokens."""
        first = u.Tests.namespace(
            worker_id="w0",
            testrun_uid="run",
            checkout_root=tmp_path,
        )
        second = u.Tests.namespace(
            worker_id="w1",
            testrun_uid="run",
            checkout_root=tmp_path,
        )
        tests.tm.that(first.token, ne=second.token)
        tests.tm.that(first.run_token, eq=second.run_token)

    @staticmethod
    def test_checkout_change_changes_the_token(
        tmp_path: Path,
        tmp_path_factory: t.Tests.TempPathFactory,
    ) -> None:
        """Two checkouts derive different tokens and checkout digests."""
        other = tmp_path_factory.mktemp("other-checkout")
        first = u.Tests.namespace(
            worker_id="w0",
            testrun_uid="run",
            checkout_root=tmp_path,
        )
        second = u.Tests.namespace(
            worker_id="w0",
            testrun_uid="run",
            checkout_root=other,
        )
        tests.tm.that(first.token, ne=second.token)
        tests.tm.that(first.checkout, ne=second.checkout)

    @staticmethod
    def test_run_namespace_fixture_is_session_stable(
        run_namespace: p.Tests.TestNamespace,
        run_namespace_again: p.Tests.TestNamespace,
    ) -> None:
        """The session fixture returns the same namespace within a run."""
        tests.tm.that(run_namespace.token, eq=run_namespace_again.token)


@flext_infra.FlextInfraTestRunner.nodes.fixture
def run_namespace_again(run_namespace: p.Tests.TestNamespace) -> p.Tests.TestNamespace:
    """Second injection point proving session scope.

    Returns:
        The resulting ``m.Tests.TestNamespace``.

    """
    return run_namespace
