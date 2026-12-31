# AGENTS.md — flext-tests

Law: `~/.agents/rules/law.md`. Workspace contract: the branch-matched
[FLEXT root](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md)
(`../AGENTS.md` inside the workspace). This file holds only this package's facts.

**Package:** `flext_tests` · deps: `flext-cli`, `flext-core`, `flext-infra`

## Overview

Shared test infrastructure for typed matchers, fixtures, builders, and the generic Make
framework. Every FLEXT package test suite consumes it.

## Structure

```text
src/flext_tests/
├── api.py base.py case.py  # FlextTests facade, FlextTestsServiceBase, FlextTestsCase
├── tmatchers.py            # public tm (matchers)
├── conftest_plugin.py enforcement_plugin.py  # pytest11 entry points
├── collection_plugin.py _collection/  # plugin that the flext-infra runner activates
├── cli.py _cli_docker.py   # flext-tests console script
├── files.py domains.py docker.py _docker_surface.py
├── constants.py typings.py protocols.py models.py utilities.py
├── _constants/ _models/ _protocols/ _typings/ _utilities/ _fixtures/
└── assets/ config/
```

## Code Map

| Symbol                                    | Kind     | Location                          | Role                                                             |
| ----------------------------------------- | -------- | --------------------------------- | ---------------------------------------------------------------- |
| `tm`                                      | facade   | `tmatchers.py`                    | matchers — `tm.ok` / `tm.that` / `tm.fail`                       |
| `FlextTestsServiceBase`, `FlextTestsCase` | classes  | `base.py`                         | test service anchors                                             |
| pytest plugin                             | module   | `conftest_plugin.py`              | pytest11 entry (fixtures/enforcement)                            |
| `u.Tests.cli_in_process`                  | method   | `_utilities/testcontext.py`       | in-process CLI runner with streams, env scope and signal restore |
| scenario templates                        | fixtures | `tests/fixtures/enforcement/*.j2` | sandbox sources rendered with `u.Cli.template_render`            |

`api.py` is the thin `FlextTests` MRO facade over `FlextTestsServiceBase`; the package
is test tooling, not a runtime dependency.

## Conventions (specific to this package)

- Assert via `tm.*`, never bare `assert`. Tests are behavior-only through public
  facades, without mocks or patching the system under test.
- Use `c/t/p/m/u` for typed fixtures and `FlextTestsUtilitiesMake` for the Make
  domain.
- Config/settings canonical pattern: ADR-005 (SSOT) and ADR-024 (DI config contract).

## Anti-Patterns / Gotchas

- `conftest_plugin.py` is the pytest11 entry point. Packages receive fixtures and
  shared pytest configuration through it and never duplicate them locally.
  It registers the runner's shared ini options independently of the optional
  timing adapter `flext_tests.enforcement_plugin` (slow budget, durations,
  near-limit gate). Disabling that adapter by name must not make those options
  unknown or require a consumer-side warning filter.
- A run owns one temporary directory below the settings' `runtime_dir`
  (`XDG_RUNTIME_DIR`, in memory on the shared host). `_fixtures/scratch_storage.py`
  points `tmp_path`, `tempfile` and `TMPDIR` to it, in workers and child processes too,
  and removes it when the run ends; the next run removes what a killed one left. A
  caller that names `--basetemp` keeps that directory for `tmp_path`. State that runs
  share, such as scratch storage and Docker leases, derives from the settings'
  `shared_root`, never from `tempfile.gettempdir()`.
- `project.runtime_dependency_overlay` in `config/workspace.yaml` owns the additional
  pytest plugins shipped to installed consumers. `make check` projects those requirements
  into package metadata.

## Commands

Run from the workspace root (selector-free; the root dispatcher routes to every
member — `PROJECT=` is not a root Make variable):

```bash
make check
make tests
```
