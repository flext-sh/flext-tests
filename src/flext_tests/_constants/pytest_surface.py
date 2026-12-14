"""Native test runner constants for the test tier."""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_infra import FlextInfraTestRunner

if TYPE_CHECKING:
    from typing import ClassVar


class FlextTestsConstantsPytest:
    """Test tier SDK bindings."""

    MARK: ClassVar[FlextInfraTestRunner.nodes.MarkGenerator] = (
        FlextInfraTestRunner.nodes.mark
    )
    ExitCode = FlextInfraTestRunner.nodes.ExitCode
    FixtureLookupError = FlextInfraTestRunner.nodes.FixtureLookupError
    UsageError = FlextInfraTestRunner.nodes.UsageError


__all__: list[str] = ["FlextTestsConstantsPytest"]
