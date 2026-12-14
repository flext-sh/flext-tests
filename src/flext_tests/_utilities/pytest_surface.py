"""Native test runner utilities for the test tier."""

from __future__ import annotations

from flext_core import FlextTypingNativeExport
from flext_infra import FlextInfraTestRunner


class FlextTestsUtilitiesPytest:
    """Test tier SDK bindings."""

    approx = FlextTypingNativeExport(FlextInfraTestRunner.nodes.approx)
    exit = FlextTypingNativeExport(FlextInfraTestRunner.nodes.exit)
    # ``skip`` is a pytest outcome object called like a function (its
    # class declares ``__call__``), so ``u`` owns it beside ``exit``.
    # ``fail`` is not published: ``u.Tests`` inherits this class ahead of
    # its result matchers, and the matcher ``fail`` owns that name.
    fixture = FlextTypingNativeExport(FlextInfraTestRunner.nodes.fixture)
    hookimpl = FlextTypingNativeExport(FlextInfraTestRunner.nodes.hookimpl)
    importorskip = FlextTypingNativeExport(FlextInfraTestRunner.nodes.importorskip)
    main = FlextTypingNativeExport(FlextInfraTestRunner.nodes.main)
    monkeypatch_context = FlextTypingNativeExport(
        FlextInfraTestRunner.nodes.MonkeyPatch.context
    )
    param = FlextTypingNativeExport(FlextInfraTestRunner.nodes.param)
    raises = FlextTypingNativeExport(FlextInfraTestRunner.nodes.raises)
    skip = FlextTypingNativeExport(FlextInfraTestRunner.nodes.skip)
    warns = FlextTypingNativeExport(FlextInfraTestRunner.nodes.warns)


__all__: list[str] = ["FlextTestsUtilitiesPytest"]
