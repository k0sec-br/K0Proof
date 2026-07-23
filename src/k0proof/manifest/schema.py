"""JSON Schema representation of the current manifest model."""

from __future__ import annotations

from typing import Any

from k0proof.manifest.constants import SUPPORTED_SCHEMA_VERSION
from k0proof.manifest.models import ScenarioManifest


def build_manifest_json_schema() -> dict[str, Any]:
    """Build the deterministic JSON Schema for the supported contract."""

    schema = ScenarioManifest.model_json_schema(
        mode="validation",
        ref_template="#/$defs/{model}",
    )
    schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    schema["$id"] = (
        "https://raw.githubusercontent.com/k0sec-br/K0Proof/"
        f"develop/schema/manifest-v{SUPPORTED_SCHEMA_VERSION}.json"
    )
    schema["title"] = f"K0Proof Scenario Manifest v{SUPPORTED_SCHEMA_VERSION}"
    return schema
