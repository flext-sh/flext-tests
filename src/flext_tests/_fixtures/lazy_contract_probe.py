"""Clean-interpreter probe measuring one lazy-import step of a package.

Run by file path, never as ``-m``, so the probe itself imports nothing of the
package under test before the measured step. It uses the standard library only.
Every threshold arrives in the request JSON built by the parent from typed
constants; the single JSON report goes to stdout. Any failure escapes with its
traceback and a non-zero exit.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import gc
import json
import re
import sys
from collections.abc import Mapping, Sequence
from importlib import import_module


class FlextTestsLazyContractProbe:
    """Measure what one import or one facade-letter access loads."""

    @staticmethod
    def run(
        request: Mapping[str, str | Sequence[str]],
    ) -> Mapping[str, Sequence[str] | int]:
        """Measure the requested step and return the report fields.

        Returns:
            The report fields of ``m.Tests.LazyContractReport``.

        """
        package = str(request["package"])
        mode = request["mode"]
        before = set(sys.modules)
        module = import_module(package)
        if mode == request["discover_mode"]:
            pattern = re.compile(str(request["letter_pattern"]))
            return {
                "facade_letters": sorted(n for n in module.__all__ if pattern.fullmatch(n)),
            }
        owners: set[str] = set()
        if mode == request["letter_mode"]:
            facade = getattr(module, str(request["letter"]))
            owners = {
                owner.__module__
                for owner in getattr(facade, "__mro__", ())
                if owner.__module__.startswith(f"{package}.")
            }
        loaded = set(sys.modules) - before
        tops = {name.split(".")[0] for name in loaded}
        prefixes = tuple(request["allowed_prefixes"])
        stand_ins = set(request["stand_in_names"])
        return {
            "package_modules": sorted(n for n in loaded if n.startswith(f"{package}.")),
            "third_party_modules": sorted(
                top
                for top in tops - {package, *sys.stdlib_module_names}
                if not top.startswith(prefixes)
            ),
            "forbidden_modules": sorted(
                name for name in request["forbidden_modules"] if name in loaded
            ),
            "owner_modules": sorted(owners),
            "stand_ins_built": sum(
                1 for item in gc.get_objects() if type(item).__name__ in stand_ins
            ),
        }


if __name__ == "__main__":
    sys.stdout.write(
        json.dumps(FlextTestsLazyContractProbe.run(json.loads(sys.argv[1]))) + "\n",
    )
