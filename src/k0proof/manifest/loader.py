"""Read-only, defensive loading for Scenario Manifest YAML files."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError
from yaml.constructor import ConstructorError
from yaml.events import AliasEvent, DocumentStartEvent
from yaml.nodes import MappingNode

from k0proof.manifest.constants import MAX_MANIFEST_BYTES
from k0proof.manifest.errors import ManifestLoadError, ManifestValidationError
from k0proof.manifest.models import ScenarioManifest
from k0proof.manifest.paths import resolve_pack_file


class _UniqueKeySafeLoader(yaml.SafeLoader):
    """SafeLoader variant that rejects duplicate mapping keys."""

    def construct_mapping(
        self,
        node: MappingNode,
        deep: bool = False,
    ) -> dict[Any, Any]:
        self.flatten_mapping(node)
        mapping: dict[Any, Any] = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            try:
                duplicate = key in mapping
            except TypeError as error:
                raise ConstructorError(
                    "while constructing a mapping",
                    node.start_mark,
                    "found an unhashable mapping key",
                    key_node.start_mark,
                ) from error
            if duplicate:
                raise ConstructorError(
                    "while constructing a mapping",
                    node.start_mark,
                    f"found duplicate key {key!r}",
                    key_node.start_mark,
                )
            mapping[key] = self.construct_object(value_node, deep=deep)
        return mapping


def load_manifest(
    manifest_path: str | Path,
    *,
    pack_root: str | Path | None = None,
    check_referenced_paths: bool = True,
) -> ScenarioManifest:
    """Load and validate a manifest without creating runtime resources."""

    path = Path(manifest_path)
    try:
        resolved_manifest = path.resolve(strict=True)
    except OSError as error:
        raise ManifestLoadError(f"Manifest file does not exist: {path}") from error
    if not resolved_manifest.is_file():
        raise ManifestLoadError(f"Manifest path must be a regular file: {path}")

    root = (
        _resolve_pack_root(Path(pack_root)) if pack_root is not None else resolved_manifest.parent
    )
    if not resolved_manifest.is_relative_to(root):
        raise ManifestLoadError("Manifest file must be located inside the Scenario Pack root.")

    source = _read_manifest_text(resolved_manifest)
    data = _parse_yaml_document(source)
    manifest = validate_manifest_data(data)

    if check_referenced_paths:
        for relative_path in manifest.referenced_paths:
            resolve_pack_file(root, relative_path)
    return manifest


def _resolve_pack_root(pack_root: Path) -> Path:
    try:
        resolved_root = pack_root.resolve(strict=True)
    except OSError as error:
        raise ManifestLoadError(
            f"Scenario Pack root does not exist or cannot be accessed: {pack_root}"
        ) from error
    if not resolved_root.is_dir():
        raise ManifestLoadError(f"Scenario Pack root must be a directory: {pack_root}")
    return resolved_root


def validate_manifest_data(data: Mapping[str, Any] | object) -> ScenarioManifest:
    """Validate already-parsed data and return an immutable model."""

    if not isinstance(data, Mapping):
        raise ManifestLoadError("Manifest root must be a YAML mapping.")
    try:
        return ScenarioManifest.model_validate(dict(data))
    except ValidationError as error:
        raise ManifestValidationError.from_pydantic(error) from error


def _read_manifest_text(path: Path) -> str:
    try:
        size = path.stat().st_size
    except OSError as error:
        raise ManifestLoadError(f"Unable to inspect manifest file: {path}") from error
    if size > MAX_MANIFEST_BYTES:
        raise ManifestLoadError(f"Manifest exceeds the {MAX_MANIFEST_BYTES}-byte size limit.")

    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        raise ManifestLoadError("Manifest must use UTF-8 encoding.") from error
    except OSError as error:
        raise ManifestLoadError(f"Unable to read manifest file: {path}") from error


def _parse_yaml_document(source: str) -> object:
    document_count = 0
    try:
        for event in yaml.parse(source, Loader=yaml.SafeLoader):
            if isinstance(event, AliasEvent):
                raise ManifestLoadError("YAML aliases are not supported in Scenario Manifests.")
            if isinstance(event, DocumentStartEvent):
                document_count += 1
        if document_count != 1:
            raise ManifestLoadError("Manifest must contain exactly one YAML document.")

        # The custom loader derives from SafeLoader and additionally rejects duplicate keys.
        return yaml.load(source, Loader=_UniqueKeySafeLoader)  # noqa: S506
    except ManifestLoadError:
        raise
    except yaml.YAMLError as error:
        raise ManifestLoadError(f"Manifest YAML is invalid: {error}") from error
