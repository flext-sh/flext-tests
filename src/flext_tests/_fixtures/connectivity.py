"""Skip unavailable connectivity prerequisites before consumer fixtures run.

An integration marker alone never selects this policy. Authentication, protocol,
and application failures after transport readiness remain ordinary failures.
Only the owner's setup skip exception can emit prerequisite accounting evidence;
consumer-supplied reserved JUnit properties are discarded in every report phase.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import shutil
from collections.abc import Generator
from contextlib import ExitStack
from pathlib import Path

import pytest

import flext_tests
from flext_tests import c


class FlextTestsCapabilityPlugin:
    """Shared marker-driven applicability owner for every consumer conftest."""

    def __init__(self) -> None:
        """Own prerequisite accounting for this pytest session."""
        self._prerequisite_skip_key = pytest.StashKey[
            tuple[BaseException, pytest.Mark, str]
        ]()
        self._prerequisite_report_key = pytest.StashKey[bool]()
        self._sessions = ExitStack()
        self._claimed: dict[str, flext_tests.FlextTestsDocker] = {}

    def pytest_sessionfinish(self) -> None:
        """Release every claim, including when setup or an assertion failed."""
        self._claimed.clear()
        self._sessions.close()

    @staticmethod
    def pytest_addoption(parser: pytest.Parser) -> None:
        """Declare the Make CI token keys the generated pytest config projects."""
        parser.addini(
            c.Tests.DOCKER_CI_VARIABLE_INI,
            default="",
            help="Make CI token variable (projected from flext-infra).",
        )
        parser.addini(
            c.Tests.DOCKER_CI_VALUE_INI,
            default="",
            help="Make CI token value (projected from flext-infra).",
        )

    @staticmethod
    def pytest_configure(config: pytest.Config) -> None:
        config.addinivalue_line(
            "markers",
            "connectivity(required_vars=(), url_var=None, host=None, port=None, "
            "executables=()): external test environment and host executables",
        )

    @staticmethod
    def _declaration(
        marker: pytest.Mark,
    ) -> tuple[tuple[str, ...], str | None, tuple[str, ...]]:
        if marker.args or marker.kwargs.keys() - {
            "required_vars",
            "url_var",
            "host",
            "port",
            "executables",
        }:
            msg = "Connectivity declarations require supported keyword arguments"
            raise pytest.UsageError(msg)
        required = marker.kwargs.get("required_vars", ())
        url_var = marker.kwargs.get("url_var")
        try:
            names = flext_tests.u.type_adapter(
                tuple[flext_tests.t.NonEmptyStr, ...] | list[flext_tests.t.NonEmptyStr]
            ).validate_python(required, strict=True)
        except flext_tests.m.ValidationError as exc:
            msg = "Connectivity required_vars must be names"
            raise pytest.UsageError(msg) from exc
        if any(not name.strip() for name in names):
            msg = "Connectivity required_vars must be names"
            raise pytest.UsageError(msg)
        if url_var is not None and (
            not isinstance(url_var, str) or not url_var.strip()
        ):
            msg = "Connectivity url_var must be a name"
            raise pytest.UsageError(msg)
        host = marker.kwargs.get("host")
        port = marker.kwargs.get("port")
        if host is not None or port is not None:
            try:
                flext_tests.u.type_adapter(
                    tuple[flext_tests.t.NonEmptyStr, flext_tests.t.PortNumber]
                ).validate_python((host, port), strict=True)
            except flext_tests.m.ValidationError as exc:
                msg = "Connectivity host and port must be a string and an integer"
                raise pytest.UsageError(msg) from exc
            if isinstance(host, str) and not host.strip():
                msg = "Connectivity host and port must be a string and an integer"
                raise pytest.UsageError(msg)
        return tuple(names), url_var, FlextTestsCapabilityPlugin._executables(marker)

    def _reason(
        self,
        root: Path,
        marker: pytest.Mark,
        declaration: tuple[tuple[str, ...], str | None, tuple[str, ...]],
    ) -> str | None:
        """Resolve the unmet prerequisite for one connectivity marker.

        Returns:
            The skip reason, or ``None`` when the environment is ready.

        """
        required, url_var, executables = declaration
        missing = tuple(name for name in executables if shutil.which(name) is None)
        if missing:
            return f"Host executable is unavailable: {', '.join(missing)}"
        if executables and marker.kwargs.keys() == {"executables"}:
            return None
        return self._resolve_marker_reason(root, marker, required, url_var)

    @staticmethod
    def _executables(marker: pytest.Mark) -> tuple[str, ...]:
        """Validate the host executables one marker declares.

        Returns:
            The declared executable names, empty when none is declared.

        Raises:
            pytest.UsageError: If ``executables`` is not a sequence of names.

        """
        try:
            names = flext_tests.u.type_adapter(
                tuple[flext_tests.t.NonEmptyStr, ...] | list[flext_tests.t.NonEmptyStr]
            ).validate_python(marker.kwargs.get("executables", ()), strict=True)
        except flext_tests.m.ValidationError as exc:
            msg = "Connectivity executables must be names"
            raise pytest.UsageError(msg) from exc
        if any(not name.strip() for name in names):
            msg = "Connectivity executables must be names"
            raise pytest.UsageError(msg)
        return tuple(names)

    @staticmethod
    def _requires_docker(marker: pytest.Mark) -> bool:
        return marker.name == "docker" or (
            marker.name in c.Tests.CONNECTIVITY_MARKER_CONTAINERS
            and marker.kwargs.get("url_var") is None
            and not (
                isinstance(marker.kwargs.get("host"), str)
                and isinstance(marker.kwargs.get("port"), int)
            )
        )

    def _resolve_marker_reason(
        self,
        root: Path,
        marker: pytest.Mark,
        required: tuple[str, ...],
        url_var: str | None,
    ) -> str | None:
        if FlextTestsCapabilityPlugin._requires_docker(marker):
            # Docker-provisioned: the suite builds its own isolated environment
            # (docker_test_environment); only the daemon and container matter.
            reason = FlextTestsCapabilityPlugin._docker_reason(root)
            if reason is not None or marker.name == c.Tests.DOCKER_CONNECTIVITY_MARKER:
                return reason
            return self._provisioned_reason(root, marker)
        return FlextTestsCapabilityPlugin._container_reason(marker, required, url_var)

    @staticmethod
    def _docker_reason(root: Path) -> str | None:
        """Require the untracked ``.env`` to name the daemon, then probe it.

        Returns:
            The unmet prerequisite, or ``None`` when the named daemon answers.

        """
        client = flext_tests.FlextTestsDocker(repository_root=root).client
        if client.failure:
            if client.error == c.Tests.DOCKER_NOT_CONFIGURED_REASON:
                return c.Tests.DOCKER_NOT_CONFIGURED_REASON
            return f"Docker test environment is unreachable: {client.error}"
        client.value.close()
        return None

    def _provisioned_reason(self, root: Path, marker: pytest.Mark) -> str | None:
        """Resolve a shared container's published endpoint and probe it.

        Returns:
            The unmet prerequisite, or ``None`` when the service accepts.

        Raises:
            ValueError: If the connectivity container declares no port.

        """
        container = c.Tests.CONNECTIVITY_MARKER_CONTAINERS[marker.name]
        declared = flext_tests.FlextTestsDocker.shared_target_config(container)
        if declared.port is None:
            msg = f"Connectivity container declares no port: {container}"
            raise ValueError(msg)
        # A selected capability invokes its provisioning owner explicitly.
        # That owner creates an absent service and preserves existing data.
        manager = self._claimed.get(container)
        if manager is None:
            manager = flext_tests.FlextTestsDocker.shared(
                container, repository_root=root
            )
            info = self._sessions.enter_context(manager.session())
            self._claimed[container] = manager
        else:
            info = manager.verify().unwrap()
        port = flext_tests.u.Tests.resolve_host_port(info, declared.port)
        if port.failure:
            return "External test service port is unavailable"
        return flext_tests.u.Tests.endpoint_reason((declared.host, port.value))

    @staticmethod
    def _container_reason(
        marker: pytest.Mark,
        required: tuple[str, ...],
        url_var: str | None,
    ) -> str | None:
        endpoint: tuple[str, int] | None = None
        host = marker.kwargs.get("host")
        port_number = marker.kwargs.get("port")
        if isinstance(host, str) and isinstance(port_number, int):
            endpoint = (host, port_number)
        if endpoint is None and url_var is None:
            return "External test endpoint is not declared"
        return flext_tests.u.Tests.external_environment_reason(
            required,
            endpoint=endpoint,
            url_var=url_var,
        )

    @pytest.hookimpl(wrapper=True)
    def pytest_runtest_protocol(
        self,
        item: pytest.Item,
    ) -> Generator[None, None, bool | None]:
        """Keep prerequisite accounting scoped to the selected test.

        Returns:
            The wrapped protocol outcome, or ``None`` when no markers apply.

        """
        try:
            return (yield)
        finally:
            if self._prerequisite_skip_key in item.stash:
                del item.stash[self._prerequisite_skip_key]
            if self._prerequisite_report_key in item.stash:
                del item.stash[self._prerequisite_report_key]

    def _skip_prerequisite(
        self, item: pytest.Item, marker: pytest.Mark, reason: str
    ) -> None:
        """Retain the exact owner exception, never a caller-supplied property.

        Raises:
            Exception: If a ``pytest.skip.Exception`` is caught.

        """
        try:
            pytest.skip(reason)
        except pytest.skip.Exception as exc:
            item.stash[self._prerequisite_skip_key] = (exc, marker, reason)
            raise

    @pytest.hookimpl(wrapper=True, tryfirst=True)
    def pytest_runtest_makereport(
        self, item: pytest.Item, call: pytest.CallInfo[None]
    ) -> Generator[None, pytest.TestReport, pytest.TestReport]:
        """Seal owner setup evidence after other report hooks, including teardown.

        JUnit finalizes properties from teardown; preserve the validated setup
        receipt there while removing reserved properties supplied by consumers.

        Returns:
            The sanitized report.

        """
        report = yield
        report.user_properties = [
            prop
            for prop in report.user_properties
            if not prop[0].startswith("flext_connectivity_prerequisite")
        ]
        receipt = item.stash.get(self._prerequisite_skip_key, None)
        if call.when == "setup":
            item.stash[self._prerequisite_report_key] = (
                receipt is not None
                and call.excinfo is not None
                and call.excinfo.value is receipt[0]
                and report.skipped
                and report.when == "setup"
                and report.nodeid == item.nodeid
                and isinstance(report.longrepr, tuple)
                and report.longrepr[2] == f"Skipped: {receipt[2]}"
                and any(marker is receipt[1] for marker in item.iter_markers())
            )
        elif call.when == "call" or report.skipped or report.failed:
            item.stash[self._prerequisite_report_key] = False
        if receipt is not None and item.stash.get(self._prerequisite_report_key, False):
            report.user_properties.extend([
                ("flext_connectivity_prerequisite", receipt[2]),
                ("flext_connectivity_prerequisite_phase", "setup"),
                ("flext_connectivity_prerequisite_capability", receipt[1].name),
                ("flext_connectivity_prerequisite_node", item.nodeid),
            ])
        return report

    @pytest.hookimpl(tryfirst=True)
    def pytest_runtest_setup(self, item: pytest.Item) -> None:
        """Skip before fixtures, after all consumer collection hooks added markers.

        Only connectivity markers select this policy. The flext-infra runner
        owns generic external-gate applicability, including ``remote``;
        selected services still require their declared inputs and transport.
        """
        markers = [
            marker
            for marker in item.iter_markers()
            if marker.name in {*c.Tests.CONNECTIVITY_MARKERS, "connectivity"}
        ]
        declarations = [(marker, self._declaration(marker)) for marker in markers]
        for marker, declaration in declarations:
            reason = self._reason(item.config.rootpath, marker, declaration)
            if reason is not None:
                self._skip_prerequisite(item, marker, reason)

    @pytest.hookimpl(trylast=True)
    def pytest_collection_modifyitems(self, items: list[pytest.Item]) -> None:
        """Request the isolated environment fixture for Docker-provisioned items.

        Runs last, so markers added by consumer collection hooks count.
        """
        for item in items:
            if isinstance(item, pytest.Function) and any(
                marker.name in c.Tests.CONNECTIVITY_MARKERS
                and self._requires_docker(marker)
                for marker in item.iter_markers()
            ):
                item.fixturenames.append(c.Tests.DOCKER_TEST_ENVIRONMENT_FIXTURE)

    @pytest.fixture
    @staticmethod
    def docker_test_environment(
        request: pytest.FixtureRequest,
    ) -> Generator[Path]:
        """Give a Docker-provisioned test its own generated, isolated ``.env``.

        Yields:
            The generated environment file, applied for the test's duration.

        """
        factory: pytest.TempPathFactory = request.getfixturevalue("tmp_path_factory")
        env_file = flext_tests.u.Tests.docker_environment_file(
            factory.mktemp(c.Tests.DOCKER_TEST_ENVIRONMENT_DIR),
            request.config.rootpath,
        ).unwrap()
        with flext_tests.u.Tests.env_vars_context(
            flext_tests.u.Tests.external_environment_values(env_file)
        ):
            yield env_file


__all__ = ["FlextTestsCapabilityPlugin"]
