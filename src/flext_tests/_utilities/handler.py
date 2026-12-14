"""Extracted mixin for flext_tests.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import flext_tests
from flext_tests import p


class FlextTestsUtilitiesFlextHandler:
    """Canonical namespace owner."""

    class FlextTestsUtilitiesHandlerHelpers:
        """Helpers for handler testing."""

        @staticmethod
        def create_handler_config(
            handler_id: str,
            handler_name: str,
            options: p.Tests.HandlerConfigParams | None = None,
        ) -> p.HandlerConfig:
            """Create a handler configuration model using canonical model defaults.

            Returns:
                The resulting ``m.HandlerConfig``.

            """
            params = (
                options
                if options is not None
                else flext_tests.m.Tests.HandlerConfigParams()
            )
            resolved_handler_type = (
                params.handler_type or flext_tests.c.HandlerType.COMMAND
            )
            handler: p.HandlerConfig = flext_tests.m.HandlerConfig.model_validate({
                "handler_id": handler_id,
                "handler_name": handler_name,
                "handler_type": resolved_handler_type,
                "handler_mode": params.handler_mode or resolved_handler_type,
                **(
                    {"command_timeout": params.command_timeout}
                    if params.command_timeout is not None
                    else {}
                ),
                **(
                    {"max_command_retries": params.max_command_retries}
                    if params.max_command_retries is not None
                    else {}
                ),
                **(
                    {"metadata": params.metadata} if params.metadata is not None else {}
                ),
            })
            return handler


__all__: list[str] = ["FlextTestsUtilitiesFlextHandler"]
