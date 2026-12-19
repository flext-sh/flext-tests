"""pytest surface of flext-tests, inherited from its single owner.

``c.Infra.Pytest`` declares the pytest constants once for the whole fleet
(flext_infra/_constants/pytest_surface.py); flext-tests inherits it under
``c.Tests`` instead of declaring a second copy.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_infra import FlextInfraConstants


class FlextTestsConstantsPytest(FlextInfraConstants.Pytest):
    """pytest constants inherited from ``c.Infra.Pytest``."""


__all__: list[str] = ["FlextTestsConstantsPytest"]
