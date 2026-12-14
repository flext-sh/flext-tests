# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext Tests. Typings package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext_tests._typings._starlette import ASGIApp, Receive, Scope, Send
    from flext_tests._typings.base import FlextTestsTypesBase
    from flext_tests._typings.docker import FlextTestsTypesDocker
    from flext_tests._typings.files import FlextTestsTypesFiles
    from flext_tests._typings.http import FlextTestsTypesHttp
    from flext_tests._typings.matchers import FlextTestsTypesMatchers
    from flext_tests._typings.pytest_surface import FlextTestsTypesPytest


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "ASGIApp": "._starlette",
    "FlextTestsTypesBase": ".base",
    "FlextTestsTypesDocker": ".docker",
    "FlextTestsTypesFiles": ".files",
    "FlextTestsTypesHttp": ".http",
    "FlextTestsTypesMatchers": ".matchers",
    "FlextTestsTypesPytest": ".pytest_surface",
    "Receive": "._starlette",
    "Scope": "._starlette",
    "Send": "._starlette",
}
__all__ = (
    "ASGIApp",
    "FlextTestsTypesBase",
    "FlextTestsTypesDocker",
    "FlextTestsTypesFiles",
    "FlextTestsTypesHttp",
    "FlextTestsTypesMatchers",
    "FlextTestsTypesPytest",
    "Receive",
    "Scope",
    "Send",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
