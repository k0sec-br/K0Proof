from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from k0proof import ManifestValidationError, validate_manifest_data
from k0proof.manifest.constants import SUPPORTED_SCHEMA_VERSION
from k0proof.manifest.schema import build_manifest_json_schema

REPOSITORY_ROOT = Path(__file__).parents[2]
SCHEMA_PATH = REPOSITORY_ROOT / "schema" / "manifest-v0.1.json"
EXAMPLES_PATH = REPOSITORY_ROOT / "examples" / "manifests"


def test_json_schema_is_closed_and_identifies_experimental_contract() -> None:
    schema = build_manifest_json_schema()

    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert schema["title"] == f"K0Proof Scenario Manifest v{SUPPORTED_SCHEMA_VERSION}"
    assert schema["properties"]["schema_version"]["const"] == SUPPORTED_SCHEMA_VERSION
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == set(schema["properties"])


def test_committed_json_schema_matches_pydantic_model() -> None:
    committed = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

    assert committed == build_manifest_json_schema()


def test_documented_valid_example_matches_contract() -> None:
    data = yaml.safe_load((EXAMPLES_PATH / "manifest-v0.1.example.yml").read_text(encoding="utf-8"))

    manifest = validate_manifest_data(data)

    assert manifest.id == "operation-eclipse"


def test_documented_invalid_example_is_rejected() -> None:
    data = yaml.safe_load((EXAMPLES_PATH / "manifest-v0.1.invalid.yml").read_text(encoding="utf-8"))

    with pytest.raises(ManifestValidationError) as raised:
        validate_manifest_data(data)

    locations = {issue.location for issue in raised.value.issues}
    assert "runtime.definition" in locations
    assert "emulation[0].target_url" in locations
    assert "emulation[0].command" in locations
