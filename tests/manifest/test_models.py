from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

import pytest
import yaml
from pydantic import ValidationError

from k0proof import ManifestValidationError, validate_manifest_data
from k0proof.manifest.constants import (
    MAX_CPUS,
    MAX_DISK_MEGABYTES,
    MAX_EMULATION_ATTEMPTS,
    MAX_LOG_MEGABYTES,
    MAX_MEMORY_MEGABYTES,
    MAX_PROCESSES,
    MAX_STEP_TIMEOUT_SECONDS,
    MAX_TOTAL_TIMEOUT_SECONDS,
)
from k0proof.manifest.errors import validation_context

FIXTURE_MANIFEST = Path(__file__).parents[1] / "fixtures" / "valid-pack" / "manifest.yml"


@pytest.fixture
def valid_data() -> dict[str, Any]:
    loaded = yaml.safe_load(FIXTURE_MANIFEST.read_text(encoding="utf-8"))
    assert isinstance(loaded, dict)
    return loaded


def test_manifest_preserves_separate_version_dimensions(
    valid_data: dict[str, Any],
) -> None:
    manifest = validate_manifest_data(valid_data)

    assert manifest.schema_version == "0.1"
    assert manifest.scenario_version == "0.1.0"
    assert manifest.seed.generator_version == "0.1.0"


def test_manifest_model_is_immutable(valid_data: dict[str, Any]) -> None:
    manifest = validate_manifest_data(valid_data)

    with pytest.raises(ValidationError, match="frozen"):
        manifest.__setattr__("name", "Changed")


def test_manifest_lists_all_referenced_files(valid_data: dict[str, Any]) -> None:
    manifest = validate_manifest_data(valid_data)

    assert manifest.referenced_paths == (
        "benign-controls/legitimate.yml",
        "detections/test-rule.yml",
        "emulation/test.yml",
        "ground-truth/expected.yml",
        "lab/compose.yml",
        "telemetry/application.yml",
    )


def test_manifest_rejects_unknown_execution_fields(valid_data: dict[str, Any]) -> None:
    invalid = deepcopy(valid_data)
    invalid["emulation"][0]["target_url"] = "https://example.com"
    invalid["emulation"][0]["command"] = "curl https://example.com"

    error = _validation_error(invalid)
    locations = {issue.location for issue in error.issues}

    assert "emulation[0].target_url" in locations
    assert "emulation[0].command" in locations


@pytest.mark.parametrize(
    ("path", "value", "expected_location"),
    [
        (("runtime", "egress"), "allowed", "runtime.egress"),
        (("runtime", "image_pull"), "always", "runtime.image_pull"),
        (("security", "privileged"), True, "security.privileged"),
        (("security", "root_user"), True, "security.root_user"),
        (("security", "docker_socket"), True, "security.docker_socket"),
        (
            ("security", "published_host"),
            "0.0.0.0",  # noqa: S104 - unsafe input must be rejected
            "security.published_host",
        ),
        (
            ("resources", "max_memory_megabytes"),
            MAX_MEMORY_MEGABYTES + 1,
            "resources.max_memory_megabytes",
        ),
        (("security", "host_paths"), ["/tmp"], "security.host_paths"),  # noqa: S108
        (("security", "devices"), ["/dev/null"], "security.devices"),
        (("security", "capabilities_add"), ["NET_ADMIN"], "security.capabilities_add"),
        (("resources", "max_processes"), "64", "resources.max_processes"),
    ],
)
def test_manifest_rejects_unsafe_values(
    valid_data: dict[str, Any],
    path: tuple[str, str],
    value: object,
    expected_location: str,
) -> None:
    invalid = deepcopy(valid_data)
    invalid[path[0]][path[1]] = value

    error = _validation_error(invalid)

    assert expected_location in {issue.location for issue in error.issues}


@pytest.mark.parametrize(
    "relative_path",
    [
        "/tmp/compose.yml",  # noqa: S108 - unsafe input must be rejected
        "../compose.yml",
        "lab\\compose.yml",
        " lab/compose.yml",
        "lab/./compose.yml",
        "C:/compose.yml",
        "lab/compose file.yml",
    ],
)
def test_manifest_rejects_non_portable_or_escaping_paths(
    valid_data: dict[str, Any],
    relative_path: str,
) -> None:
    invalid = deepcopy(valid_data)
    invalid["runtime"]["definition"] = relative_path

    error = _validation_error(invalid)

    assert "runtime.definition" in {issue.location for issue in error.issues}


def test_manifest_explains_that_absolute_paths_must_be_relative(
    valid_data: dict[str, Any],
) -> None:
    invalid = deepcopy(valid_data)
    invalid["runtime"]["definition"] = "/tmp/compose.yml"  # noqa: S108

    error = _validation_error(invalid)

    assert "must be relative to the Scenario Pack root" in str(error)


def test_manifest_accepts_global_safety_ceilings(valid_data: dict[str, Any]) -> None:
    boundary = deepcopy(valid_data)
    boundary["runtime"]["total_timeout_seconds"] = MAX_TOTAL_TIMEOUT_SECONDS
    boundary["runtime"]["step_timeout_seconds"] = MAX_STEP_TIMEOUT_SECONDS
    boundary["resources"] = {
        "max_memory_megabytes": MAX_MEMORY_MEGABYTES,
        "max_cpus": MAX_CPUS,
        "max_processes": MAX_PROCESSES,
        "max_disk_megabytes": MAX_DISK_MEGABYTES,
        "max_log_megabytes": MAX_LOG_MEGABYTES,
    }
    boundary["emulation"][0]["max_attempts"] = MAX_EMULATION_ATTEMPTS

    manifest = validate_manifest_data(boundary)

    assert manifest.resources.max_memory_megabytes == MAX_MEMORY_MEGABYTES
    assert manifest.emulation[0].max_attempts == MAX_EMULATION_ATTEMPTS


def test_manifest_accepts_global_safety_floors(valid_data: dict[str, Any]) -> None:
    boundary = deepcopy(valid_data)
    boundary["runtime"]["total_timeout_seconds"] = 1
    boundary["runtime"]["step_timeout_seconds"] = 1
    boundary["volumes"][0]["max_size_megabytes"] = 1
    boundary["resources"] = {
        "max_memory_megabytes": 128,
        "max_cpus": 0.1,
        "max_processes": 16,
        "max_disk_megabytes": 64,
        "max_log_megabytes": 1,
    }
    boundary["emulation"][0]["timeout_seconds"] = 1
    boundary["emulation"][0]["max_attempts"] = 1
    boundary["benign_controls"][0]["timeout_seconds"] = 1

    manifest = validate_manifest_data(boundary)

    assert manifest.runtime.total_timeout_seconds == 1
    assert manifest.resources.max_log_megabytes == 1


@pytest.mark.parametrize(
    ("section", "field", "unsafe_value"),
    [
        ("security", "privileged", 0),
        ("security", "root_user", 0),
        ("security", "docker_socket", 0),
        ("security", "no_new_privileges", 1),
        ("security", "read_only_root_filesystem", 1),
        ("seed", "required", 1),
        ("ground_truth", "participant_visible", 0),
    ],
)
def test_manifest_rejects_numeric_boolean_substitutes(
    valid_data: dict[str, Any],
    section: str,
    field: str,
    unsafe_value: int,
) -> None:
    invalid = deepcopy(valid_data)
    invalid[section][field] = unsafe_value

    error = _validation_error(invalid)

    assert f"{section}.{field}" in {issue.location for issue in error.issues}


def test_manifest_rejects_missing_resource_limit(valid_data: dict[str, Any]) -> None:
    invalid = deepcopy(valid_data)
    del invalid["resources"]["max_log_megabytes"]

    error = _validation_error(invalid)

    assert "resources.max_log_megabytes" in {issue.location for issue in error.issues}


def test_manifest_rejects_unknown_cross_references(valid_data: dict[str, Any]) -> None:
    invalid = deepcopy(valid_data)
    invalid["emulation"][0]["targets"] = ["external-target"]

    error = _validation_error(invalid)

    assert "unknown references: external-target" in str(error)


def test_manifest_rejects_duplicate_identifiers(valid_data: dict[str, Any]) -> None:
    invalid = deepcopy(valid_data)
    invalid["services"].append(deepcopy(invalid["services"][0]))

    error = _validation_error(invalid)

    assert "services.id contains duplicates: application" in str(error)
    assert "services.compose_service contains duplicates: application" in str(error)


def test_manifest_rejects_same_vulnerable_and_patched_target(
    valid_data: dict[str, Any],
) -> None:
    invalid = deepcopy(valid_data)
    invalid["versions"]["patched"]["build_target"] = "vulnerable"

    error = _validation_error(invalid)

    assert "versions" in {issue.location for issue in error.issues}
    assert "must be different" in str(error)


def test_manifest_requires_each_regression_assertion_kind(
    valid_data: dict[str, Any],
) -> None:
    invalid = deepcopy(valid_data)
    invalid["assertions"] = [
        assertion for assertion in invalid["assertions"] if assertion["kind"] != "cleanup_complete"
    ]

    error = _validation_error(invalid)

    assert "cleanup_complete" in str(error)


def test_manifest_rejects_ground_truth_visibility(valid_data: dict[str, Any]) -> None:
    invalid = deepcopy(valid_data)
    invalid["ground_truth"]["participant_visible"] = True

    error = _validation_error(invalid)

    assert "ground_truth.participant_visible" in {issue.location for issue in error.issues}


def test_validation_context_omits_raw_pydantic_input(
    valid_data: dict[str, Any],
) -> None:
    invalid = deepcopy(valid_data)
    invalid["emulation"][0]["command"] = "sensitive-value-that-must-not-leak"
    error = _validation_error(invalid)

    context = validation_context(error)

    assert context["error"] == "ManifestValidationError"
    assert "sensitive-value-that-must-not-leak" not in str(context)


def _validation_error(data: dict[str, Any]) -> ManifestValidationError:
    with pytest.raises(ManifestValidationError) as raised:
        validate_manifest_data(data)
    return raised.value
