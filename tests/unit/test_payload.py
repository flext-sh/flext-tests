"""Public contracts for lossless native payload ownership.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import re
from datetime import UTC, datetime
from pathlib import Path

from flext_infra import FlextInfraTestRunner

from tests import FlextTestsFiles, c, m, p, t, tm, u


class FlextTestsPayloadIdentityParts:
    """Payload identity, matcher, and arm-shape contracts (uncollected parts)."""

    @staticmethod
    def test_native_atoms_preserve_identity() -> None:
        """Test native atoms preserve identity."""
        leaves = (
            "  meaningful whitespace  ",
            7,
            1.5,
            True,
            b"\x00\xff",
            datetime.now(UTC),
            UTC,
            Path("native-payload"),
            str,
            m.Tests.Value(data="model leaf", count=1),
        )
        for leaf in leaves:
            payload = m.Tests.Payload(kind="atom", atom=leaf)
            tm.ok(payload.atom is leaf)

    @staticmethod
    def test_owned_tree_validation_preserves_nested_model_identity() -> None:
        """Test owned tree validation preserves nested model identity."""
        leaf = m.Tests.Value(data="nested", count=2)
        atom = m.Tests.Payload(kind="atom", atom=leaf)
        collection = m.Tests.Payload(kind="frozenset", items=(atom,))
        payload = m.Tests.Payload(kind="mapping", entries={"nested": collection})
        validated = m.Tests.Payload.model_validate(payload)
        tm.that(validated.entries["nested"].kind, eq="frozenset")
        tm.ok(validated.entries["nested"].items[0].atom is leaf)

    @staticmethod
    def test_matcher_preserves_native_model_identity() -> None:
        """Test matcher preserves native model identity."""
        model = m.Tests.Value(data="native matcher model", count=2)

        def is_original_model(value: p.Tests.NativeMatchValue) -> bool:
            return value is model

        tm.that(model, is_=type(model), where=is_original_model)

    @staticmethod
    def test_matcher_type_only_does_not_require_payload_conversion() -> None:
        """Test matcher type only does not require payload conversion."""
        tm.that(range(3), not_=str)
        with FlextInfraTestRunner.nodes.raises(
            AssertionError, match="wrong native type"
        ):
            tm.that(range(3), is_=str, msg="wrong native type")

    @staticmethod
    def test_deep_matcher_preserves_native_nested_leaves() -> None:
        """Test deep matcher preserves native nested leaves."""
        model = m.Tests.Value(data="nested matcher model", count=2)
        leaves: tuple[p.Tests.NativeMatchValue, ...] = (
            model,
            b"\x00\xff",
            datetime.now(UTC),
            Path("native"),
        )

        def is_original_model(value: p.Tests.NativeMatchValue) -> bool:
            return value is model

        tm.that(
            {"nested": leaves},
            deep={f"nested.{index}": leaf for index, leaf in enumerate(leaves)},
        )
        tm.that({"nested": (model,)}, deep={"nested.0": is_original_model})

    @staticmethod
    def test_type_matcher_inspects_original_payload_subject() -> None:
        """Test type matcher inspects original payload subject."""
        payload = m.Tests.Payload(
            kind="tuple",
            items=(m.Tests.Payload(kind="atom", atom=1),),
        )
        tm.that(payload, is_=type(payload))
        with FlextInfraTestRunner.nodes.raises(AssertionError):
            tm.that(payload, is_=tuple)

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.parametrize(
        "kind",
        ["atom", c.Action.LIST, "tuple", "set", "frozenset", "mapping"],
    )
    def test_attribute_rules_inspect_original_payload_subject(
        kind: t.Tests.PayloadKind,
    ) -> None:
        """Test attribute rules inspect original payload subject."""
        payload = m.Tests.Payload(kind=kind)
        tm.that({"payload": payload}, attrs_match={"payload": type(payload)})
        tm.that(
            {"nested": {"payload": payload}},
            attrs_match={"nested.payload": {"is_": type(payload)}},
        )
        container = m.Tests.Payload(kind="mapping", entries={"child": payload})
        tm.that(container, attrs_match={"entries.child": type(payload)})
        with FlextInfraTestRunner.nodes.raises(AssertionError):
            tm.that({"payload": payload}, attrs_match={"payload": str})

    @staticmethod
    def test_deep_matcher_distinguishes_missing_path_from_present_none() -> None:
        """Test deep matcher distinguishes missing path from present none."""
        expected_none = m.Tests.Payload(kind="atom", atom=None)
        tm.that({"present": None}, deep={"present": expected_none})
        with FlextInfraTestRunner.nodes.raises(AssertionError):
            tm.that({"present": None}, deep={"missing": expected_none})

    @staticmethod
    def test_matcher_preserves_exception_atom_identity() -> None:
        """Test matcher preserves exception atom identity."""
        error = ValueError("native exception atom")

        def is_original_error(value: p.Tests.NativeMatchValue) -> bool:
            return value is error

        tm.that(error, is_=ValueError, eq=error, where=is_original_error)

    @staticmethod
    def test_matcher_propagates_callback_exception_identity() -> None:
        """Test matcher propagates callback exception identity."""
        error = ValueError("predicate rejected the subject")

        def reject(_value: p.Tests.NativeMatchValue) -> bool:
            raise error

        with FlextInfraTestRunner.nodes.raises(
            ValueError, match=re.escape(str(error))
        ) as caught:
            tm.that({"native": None}, where=reject)

        tm.ok(caught.value is error)

    @staticmethod
    def test_nested_rich_values_survive_owned_tree_validation() -> None:
        """Test nested rich values survive owned tree validation."""
        leaves = (b"\x00\xff", datetime.now(UTC), UTC, Path("nested"), str)
        payload = m.Tests.Payload(
            kind="mapping",
            entries={
                "nested": m.Tests.Payload(
                    kind="tuple",
                    items=tuple(
                        m.Tests.Payload(kind="atom", atom=leaf) for leaf in leaves
                    ),
                ),
            },
        )
        validated = m.Tests.Payload.model_validate(payload)
        for index, leaf in enumerate(leaves):
            tm.ok(validated.entries["nested"].items[index].atom is leaf)

    @staticmethod
    def test_empty_arms_remain_distinct() -> None:
        """Test empty arms remain distinct."""
        for kind in ("atom", c.Action.LIST, "tuple", "set", "frozenset", "mapping"):
            payload = m.Tests.Payload.model_validate({"kind": kind})
            tm.that(payload.kind, eq=kind)
            tm.ok(payload.atom is None)
            tm.fail(bool(payload.items))
            tm.fail(bool(payload.entries))

    @staticmethod
    def test_rejects_atom_with_children() -> None:
        """Test rejects atom with children."""
        child = m.Tests.Payload(kind="atom", atom=1)
        with FlextInfraTestRunner.nodes.raises(
            c.ValidationError, match="atom payload cannot"
        ):
            m.Tests.Payload(kind="atom", items=(child,))

    @staticmethod
    def test_rejects_mapping_with_atom() -> None:
        """Test rejects mapping with atom."""
        with FlextInfraTestRunner.nodes.raises(
            c.ValidationError, match="mapping payload cannot"
        ):
            m.Tests.Payload(kind="mapping", atom="discarded")


class TestsFlextTestsPayload(FlextTestsPayloadIdentityParts):
    """Payload model contracts independent of JSON projection."""

    @staticmethod
    @FlextInfraTestRunner.nodes.mark.parametrize("native", [[1, 2], {1, 2}])
    def test_native_collection_roundtrip(
        native: list[int] | set[int],
        tmp_path: Path,
    ) -> None:
        """Public file conversion preserves native collection values."""
        path = FlextTestsFiles(base_dir=tmp_path).create(
            {"values": native},
            "collection.json",
        )
        restored = u.Cli.json_read(path).unwrap()
        tm.that(restored["values"], eq=sorted(native))

    class Tests:
        """flext-tests payload test namespace."""

    @staticmethod
    def test_rejects_collection_with_entries() -> None:
        """Test rejects collection with entries."""
        child = m.Tests.Payload(kind="atom", atom=1)
        with FlextInfraTestRunner.nodes.raises(
            c.ValidationError, match="collection payload cannot"
        ):
            m.Tests.Payload(kind=c.Action.LIST, entries={"discarded": child})

    @staticmethod
    def test_rejects_unknown_arm() -> None:
        """Test rejects unknown arm."""
        with FlextInfraTestRunner.nodes.raises(c.ValidationError):
            m.Tests.Payload.model_validate({"kind": "unknown"})

    @staticmethod
    def test_none_is_an_atom_not_a_payload_document() -> None:
        """Test none is an atom not a payload document."""
        payload = m.Tests.Payload(kind="atom", atom=None)
        tm.ok(payload.atom is None)
        with FlextInfraTestRunner.nodes.raises(c.ValidationError):
            m.Tests.Payload.model_validate(None)

    @staticmethod
    def test_rejects_unsupported_leaf() -> None:
        """Test rejects unsupported leaf."""
        with FlextInfraTestRunner.nodes.raises(c.ValidationError):
            m.Tests.Payload.model_validate({"kind": "atom", "atom": range(3)})

    @staticmethod
    def test_rejects_extra_fields() -> None:
        """Test rejects extra fields."""
        with FlextInfraTestRunner.nodes.raises(c.ValidationError):
            m.Tests.Payload.model_validate({"kind": "atom", "unexpected": 1})

    @staticmethod
    def test_arm_cannot_change_after_validation() -> None:
        """Test arm cannot change after validation."""
        payload = m.Tests.Payload(kind="atom", atom=1)
        tm.rejects_assignment(
            payload,
            "kind",
            "mapping",
            expected=c.ValidationError,
            match="frozen",
        )
        tm.that(payload.kind, eq="atom")
        tm.that(payload.atom, eq=1)

    @staticmethod
    def test_mapping_owns_its_children() -> None:
        """Test mapping owns its children."""
        child = m.Tests.Payload(kind="atom", atom=1)
        children = {"value": child}
        payload = m.Tests.Payload(kind="mapping", entries=children)
        children.clear()
        tm.ok(payload.entries["value"] is child)
        tm.rejects_assignment(
            payload,
            "entries",
            {},
            expected=c.ValidationError,
            match="frozen",
        )
        tm.ok(payload.entries["value"] is child)

    @staticmethod
    def test_binary_file_roundtrip_preserves_non_utf8_bytes(
        tmp_path: Path,
    ) -> None:
        """Test binary file roundtrip preserves non utf8 bytes."""
        content = b"\x00\xff\xfe"
        path = FlextTestsFiles(base_dir=tmp_path).create(
            content,
            "native.bin",
            options=FlextTestsFiles.CreateOptions(fmt=c.Tests.FILE_FORMAT_BIN),
        )
        tm.ok(path.read_bytes() == content)

    @staticmethod
    def test_textual_projection_rejects_invalid_utf8(tmp_path: Path) -> None:
        """Test textual projection rejects invalid utf8."""
        with FlextInfraTestRunner.nodes.raises(UnicodeDecodeError):
            FlextTestsFiles(base_dir=tmp_path).create(
                {"binary": b"\xff"},
                "native.json",
                options=FlextTestsFiles.CreateOptions(fmt=c.Tests.FILE_FORMAT_JSON),
            )
        tm.fail((tmp_path / "native.json").exists())

    @staticmethod
    def test_native_ingress_rejects_string_key_collisions(tmp_path: Path) -> None:
        """Test native ingress rejects string key collisions."""
        with FlextInfraTestRunner.nodes.raises(
            ValueError, match="mapping key collision"
        ):
            FlextTestsFiles(base_dir=tmp_path).create(
                {1: "numeric", c.ParserBooleanToken.ONE: "text"},
                "collision.json",
            )
        tm.fail((tmp_path / "collision.json").exists())

    @staticmethod
    def test_native_ingress_rejects_unsupported_nested_leaf(
        tmp_path: Path,
    ) -> None:
        """Test native ingress rejects unsupported nested leaf."""
        with FlextInfraTestRunner.nodes.raises(
            TypeError, match="Unsupported native payload leaf"
        ):
            FlextTestsFiles(base_dir=tmp_path).create(
                {"nested": [range(3)]},
                "unsupported.json",
            )
        tm.fail((tmp_path / "unsupported.json").exists())

    @staticmethod
    def test_format_detection_does_not_serialize_a_native_model() -> None:
        """Test format detection does not serialize a native model."""
        model = m.Tests.Payload(kind="atom", atom=str)
        for filename, expected in (
            ("native.json", c.Cli.FILE_FORMAT_JSON),
            ("native.yaml", c.Cli.FILE_FORMAT_YAML),
        ):
            detected = u.Cli.files_detect_format_from_content(model, filename)
            tm.that(detected, eq=expected)
        detected = u.Cli.files_detect_format_from_content(
            model,
            "native.yaml",
            c.Cli.FILE_FORMAT_JSON,
        )
        tm.that(detected, eq=c.Cli.FILE_FORMAT_JSON)
        tm.ok(model.atom is str)
        with FlextInfraTestRunner.nodes.raises(c.PydanticSerializationError):
            model.model_dump_json()

    @staticmethod
    def test_model_file_export_uses_selected_wire_format(tmp_path: Path) -> None:
        """Test model file export uses selected wire format."""
        model = m.Tests.Value(data="native model", count=7)
        files = FlextTestsFiles(base_dir=tmp_path)
        json_path = files.create(model, "native.json")
        yaml_path = files.create(model, "native.yaml")
        explicit_json_path = files.create(
            model,
            "explicit.yaml",
            options=FlextTestsFiles.CreateOptions(fmt=c.Tests.FILE_FORMAT_JSON),
        )
        json_content = u.Cli.json_read(json_path).unwrap()
        yaml_content = u.Cli.yaml_parse(yaml_path.read_text()).unwrap()
        explicit_content = u.Cli.json_read(explicit_json_path).unwrap()
        tm.that(json_content["data"], eq=model.data)
        tm.that(yaml_content["data"], eq=model.data)
        tm.that(explicit_content["data"], eq=model.data)
        tm.that(model.count, eq=7)
