"""ASGI callable contracts for in-process route tests.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_tests import _typings


class FlextTestsTypesHttp:
    """ASGI contracts the test toolkit accepts without importing a client."""

    type AsgiApp = _typings.ASGIApp
    type AsgiScope = _typings.Scope
    type AsgiReceive = _typings.Receive
    type AsgiSend = _typings.Send


__all__ = ["FlextTestsTypesHttp"]
