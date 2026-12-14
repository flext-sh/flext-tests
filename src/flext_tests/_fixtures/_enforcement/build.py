"""Enforcement item construction for the pytest plugin.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import flext_tests
from flext_tests import m
from flext_tests._fixtures import _enforcement

if TYPE_CHECKING:
    from collections.abc import Sequence

    from flext_tests import p


if TYPE_CHECKING:
    import pytest


class FlextTestsEnforcementBuilder:
    """Build synthetic enforcement items for active collection-time rules."""

    @classmethod
    def build_items(
        cls,
        session: pytest.Session,
        cfg: p.Tests.EnforcementDispatcherConfig,
        *,
        collected_items: Sequence[pytest.Item],
    ) -> list[pytest.Item]:
        """Return one enforcement item per rule and offending project."""
        repository_root = cfg.repository_root
        if repository_root is None:
            return []
        project_names = flext_tests.u.Tests.collected_project_names(
            items=collected_items,
            repository_root=repository_root,
        )
        # Only a collected member project is scanned, so only then is the
        # rule catalog read; building it otherwise feeds nothing.
        if not project_names:
            return []
        rules = flext_tests.u.Tests.active_rules(cfg)
        # Catalog rows naming engine rules, plus included ids the catalog does
        # not own (engine rule ids), must all be declared by the engine.
        required_rule_ids = frozenset({
            *(
                rule_id
                for rule in rules
                if isinstance(rule.source, m.Tests.EnforcementInfraRuleSource)
                for rule_id in rule.source.rule_ids
            ),
            *(cfg.include - {rule.id for rule in rules}),
        })
        engine_selected = not cfg.include or bool(required_rule_ids)
        context = m.Tests.EnforcementBuildContext(
            infra_findings=flext_tests.u.Tests.infra_rule_findings(
                repository_root,
                project_names=project_names,
                required_rule_ids=required_rule_ids,
            ).unwrap()
            if engine_selected
            else None,
            project_names=project_names,
        )
        collector = _enforcement.FlextTestsFixturesEnforcementCollector.from_parent(
            parent=session,
            name="flext-enforcement",
        )
        return [
            *_enforcement.FlextTestsEnforcementValidators.build_infra_rule_items(
                collector,
                cfg,
                context,
            ),
        ]


__all__: list[str] = ["FlextTestsEnforcementBuilder"]
