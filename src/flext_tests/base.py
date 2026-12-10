"""Generic service surface for flext-tests.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from collections.abc import Callable, Generator
from contextlib import contextmanager
from typing import Self

import flext_core
from flext_core import FlextContainer

from flext_tests import FlextTestsSettings, m, p


class FlextTestsServiceBase[TDomainResult: p.Base = p.Base](
    flext_core.s[TDomainResult]
):
    """Base service for test packages with the ``Tests`` settings namespace."""

    @classmethod
    def test_settings_type(cls) -> type[FlextTestsSettings]:
        """Return the concrete test settings type declared by the service MRO.

        Raises:
            TypeError: If ``settings_type is None``; or if ``not
                issubclass(settings_type, FlextTestsSettings)``.

        """
        settings_type = cls.runtime_bootstrap_options().settings_type
        if settings_type is None:
            msg = f"{cls.__name__} must declare a FlextTestsSettings subclass"
            raise TypeError(msg)
        if not isinstance(settings_type, type):
            msg = f"{cls.__name__} must bootstrap a FlextTestsSettings class"
            raise TypeError(msg)
        if not flext_core.u.subclass_view(settings_type, FlextTestsSettings):
            msg = (
                f"{cls.__name__} must bootstrap a FlextTestsSettings subclass, "
                f"got {settings_type.__name__}"
            )
            raise TypeError(msg)
        return settings_type

    @classmethod
    def fetch_logger(cls) -> p.Logger:
        """Return the canonical logger the shared test service's runtime elected.

        Reads the runtime instead of the deprecated ``logger`` property, whose
        replacement for emitting is the Law 8 facade ``u.trace``/``u.debug``/
        ``u.info``/``u.warning``/``u.error``/``u.fatal`` (operator order
        2026-12-08). A helper that kept the property made every fleet suite
        using it raise ``DeprecationWarning``.
        """
        return cls.fetch_global().runtime.logger

    @classmethod
    def fetch_settings(cls) -> FlextTestsSettings:
        """Return the most specific test settings type declared by the service."""
        settings_type = cls.test_settings_type()
        resolved_settings = cls.fetch_global().settings
        if isinstance(resolved_settings, settings_type):
            return resolved_settings
        return settings_type.model_validate(resolved_settings)

    @classmethod
    def with_test_settings(cls, **overrides: p.SettingsOverride | None) -> Self:
        """Bind an isolated snapshot of the most specific test settings tree.

        Returns:
            The resulting ``Self``.

        """
        return cls.with_settings(cls.fetch_settings().clone(**overrides))

    @classmethod
    @contextmanager
    def isolated_test_runtime(
        cls,
        build: Callable[[], Self] | None = None,
        **overrides: p.SettingsOverride | None,
    ) -> Generator[Self]:
        """Yield one isolated service/settings/container cycle for a test body.

        A port-bearing service has no ``fetch_global()`` (ADR-019 §4: a required
        ``t.Port`` field fails validation with no arguments); pass ``build`` to
        construct it explicitly with its real adapters. ``overrides`` is only
        valid for a port-free service resolved through ``with_test_settings``.
        """
        settings_type = cls.test_settings_type()
        FlextContainer.reset_for_testing()
        settings_type.reset_for_testing()
        cls.reset_for_testing()
        try:
            if build is not None:
                yield build()
            else:
                yield (
                    cls.with_test_settings(**overrides)
                    if overrides
                    else cls.fetch_global()
                )
        finally:
            cls.reset_for_testing()
            settings_type.reset_for_testing()
            FlextContainer.reset_for_testing()

    @classmethod
    def runtime_bootstrap_options(cls) -> p.RuntimeBootstrapOptions:
        """Provide the runtime bootstrap options bound to the test settings type.

        Returns:
            The runtime bootstrap capability consumed by the core service.

        """
        return m.RuntimeBootstrapOptions(settings_type=FlextTestsSettings)


s = FlextTestsServiceBase

__all__: list[str] = ["FlextTestsServiceBase", "s"]
