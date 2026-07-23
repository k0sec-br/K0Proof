"""Pydantic models for the experimental Scenario Manifest 0.1 contract."""

from __future__ import annotations

from collections.abc import Sequence
from enum import StrEnum
from typing import Annotated, Literal, Protocol, Self

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    StrictFloat,
    StrictInt,
    StringConstraints,
    model_validator,
)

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
from k0proof.manifest.paths import validate_pack_path


def _validate_short_text(value: str) -> str:
    if value.strip() != value:
        raise ValueError("must not contain surrounding whitespace")
    if not value or "\x00" in value or "\n" in value or "\r" in value:
        raise ValueError("must be non-empty, single-line text without NUL bytes")
    return value


def _require_exact_false(value: object) -> object:
    if value is not False:
        raise ValueError("must be the boolean false")
    return value


def _require_exact_true(value: object) -> object:
    if value is not True:
        raise ValueError("must be the boolean true")
    return value


ShortText = Annotated[
    str,
    StringConstraints(min_length=1, max_length=256),
    AfterValidator(_validate_short_text),
]
Description = Annotated[
    str,
    StringConstraints(min_length=1, max_length=2_000),
    AfterValidator(_validate_short_text),
]
KebabId = Annotated[
    str,
    StringConstraints(pattern=r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$", min_length=2, max_length=64),
]
Version = Annotated[
    str,
    StringConstraints(pattern=r"^(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)$", max_length=32),
]
ComposeName = Annotated[
    str,
    StringConstraints(pattern=r"^[a-z][a-z0-9_-]*$", min_length=1, max_length=64),
]
BuildTarget = ComposeName
PackPath = Annotated[
    str,
    StringConstraints(min_length=1, max_length=240),
    AfterValidator(validate_pack_path),
]
StandardIdentifier = Annotated[
    str,
    StringConstraints(pattern=r"^[A-Za-z0-9][A-Za-z0-9._:-]*$", min_length=2, max_length=128),
]
ReferenceUrl = Annotated[
    str,
    StringConstraints(pattern=r"^https://[^\s]+$", min_length=12, max_length=500),
]
ExactFalse = Annotated[Literal[False], BeforeValidator(_require_exact_false)]
ExactTrue = Annotated[Literal[True], BeforeValidator(_require_exact_true)]


class StrictManifestModel(BaseModel):
    """Base model that rejects unspecified contract fields."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_default=True,
    )


class HasIdentifier(Protocol):
    id: str


class Difficulty(StrEnum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class RuntimeEngine(StrEnum):
    COMPOSE = "compose"


class ServiceRole(StrEnum):
    ATTACKER = "attacker"
    APPLICATION = "application"
    PROXY = "proxy"
    DATABASE = "database"
    ACTIVITY = "activity"
    COLLECTOR = "collector"


class TelemetryKind(StrEnum):
    PROXY = "proxy"
    AUTHENTICATION = "authentication"
    APPLICATION = "application"
    DATABASE = "database"
    NETWORK = "network"


class DetectionFormat(StrEnum):
    SIGMA = "sigma"


class AssertionKind(StrEnum):
    VULNERABLE_BEHAVIOR_SUCCEEDS = "vulnerable_behavior_succeeds"
    PATCHED_BEHAVIOR_BLOCKED = "patched_behavior_blocked"
    DETECTION_MATCHES = "detection_matches"
    BENIGN_CONTROL_NO_ALERT = "benign_control_no_alert"
    LEGITIMATE_BEHAVIOR_PRESERVED = "legitimate_behavior_preserved"
    CLEANUP_COMPLETE = "cleanup_complete"


class Author(StrictManifestModel):
    name: ShortText


class RuntimeConfig(StrictManifestModel):
    engine: Literal[RuntimeEngine.COMPOSE]
    definition: PackPath
    total_timeout_seconds: Annotated[
        StrictInt,
        Field(ge=1, le=MAX_TOTAL_TIMEOUT_SECONDS),
    ]
    step_timeout_seconds: Annotated[
        StrictInt,
        Field(ge=1, le=MAX_STEP_TIMEOUT_SECONDS),
    ]
    egress: Literal["denied"]
    image_pull: Literal["never"]

    @model_validator(mode="after")
    def validate_timeout_order(self) -> Self:
        if self.step_timeout_seconds > self.total_timeout_seconds:
            raise ValueError("step_timeout_seconds must not exceed total_timeout_seconds")
        return self


class NetworkConfig(StrictManifestModel):
    id: KebabId
    internal: ExactTrue


class VolumeConfig(StrictManifestModel):
    id: KebabId
    ephemeral: ExactTrue
    max_size_megabytes: Annotated[
        StrictInt,
        Field(ge=1, le=MAX_DISK_MEGABYTES),
    ]


class ServiceConfig(StrictManifestModel):
    id: KebabId
    compose_service: ComposeName
    role: ServiceRole
    networks: Annotated[tuple[KebabId, ...], Field(min_length=1)]
    volumes: tuple[KebabId, ...]
    healthcheck_required: ExactTrue


class VersionReference(StrictManifestModel):
    service: KebabId
    build_target: BuildTarget


class ScenarioVersions(StrictManifestModel):
    vulnerable: VersionReference
    patched: VersionReference

    @model_validator(mode="after")
    def validate_distinct_targets(self) -> Self:
        if self.vulnerable.service != self.patched.service:
            raise ValueError("vulnerable and patched versions must reference the same service")
        if self.vulnerable.build_target == self.patched.build_target:
            raise ValueError("vulnerable and patched build targets must be different")
        return self


class SeedConfig(StrictManifestModel):
    required: ExactTrue
    generator_version: Version


class ResourceLimits(StrictManifestModel):
    max_memory_megabytes: Annotated[
        StrictInt,
        Field(ge=128, le=MAX_MEMORY_MEGABYTES),
    ]
    max_cpus: Annotated[
        StrictFloat,
        Field(gt=0, le=MAX_CPUS),
    ]
    max_processes: Annotated[
        StrictInt,
        Field(ge=16, le=MAX_PROCESSES),
    ]
    max_disk_megabytes: Annotated[
        StrictInt,
        Field(ge=64, le=MAX_DISK_MEGABYTES),
    ]
    max_log_megabytes: Annotated[
        StrictInt,
        Field(ge=1, le=MAX_LOG_MEGABYTES),
    ]


class SecurityPolicy(StrictManifestModel):
    privileged: ExactFalse
    root_user: ExactFalse
    docker_socket: ExactFalse
    host_paths: Annotated[tuple[str, ...], Field(max_length=0)]
    devices: Annotated[tuple[str, ...], Field(max_length=0)]
    published_host: Literal["127.0.0.1"]
    no_new_privileges: ExactTrue
    read_only_root_filesystem: ExactTrue
    capabilities_drop: Annotated[
        tuple[Literal["ALL"], ...],
        Field(min_length=1, max_length=1),
    ]
    capabilities_add: Annotated[tuple[str, ...], Field(max_length=0)]


class EmulationPlan(StrictManifestModel):
    id: KebabId
    definition: PackPath
    targets: Annotated[tuple[KebabId, ...], Field(min_length=1)]
    timeout_seconds: Annotated[
        StrictInt,
        Field(ge=1, le=MAX_STEP_TIMEOUT_SECONDS),
    ]
    max_attempts: Annotated[
        StrictInt,
        Field(ge=1, le=MAX_EMULATION_ATTEMPTS),
    ]


class BenignControl(StrictManifestModel):
    id: KebabId
    definition: PackPath
    targets: Annotated[tuple[KebabId, ...], Field(min_length=1)]
    timeout_seconds: Annotated[
        StrictInt,
        Field(ge=1, le=MAX_STEP_TIMEOUT_SECONDS),
    ]


class TelemetrySource(StrictManifestModel):
    id: KebabId
    service: KebabId
    kind: TelemetryKind
    definition: PackPath


class DetectionRule(StrictManifestModel):
    id: KebabId
    format: Literal[DetectionFormat.SIGMA]
    rule: PackPath
    telemetry_sources: Annotated[tuple[KebabId, ...], Field(min_length=1)]


class GroundTruth(StrictManifestModel):
    definition: PackPath
    participant_visible: ExactFalse


class Assertion(StrictManifestModel):
    id: KebabId
    kind: AssertionKind
    target: KebabId | Literal["runtime"]


class StandardsMappings(StrictManifestModel):
    attack: Annotated[tuple[StandardIdentifier, ...], Field(min_length=1)]
    d3fend: tuple[StandardIdentifier, ...]
    owasp: Annotated[tuple[StandardIdentifier, ...], Field(min_length=1)]
    references: Annotated[tuple[ReferenceUrl, ...], Field(min_length=1)]


class ScenarioManifest(StrictManifestModel):
    """Complete manifest contract for one experimental Scenario Pack."""

    schema_version: Literal["0.1"]
    scenario_version: Version
    id: KebabId
    name: ShortText
    description: Description
    license: StandardIdentifier
    authors: Annotated[tuple[Author, ...], Field(min_length=1)]
    difficulty: Difficulty
    prerequisites: tuple[ShortText, ...]
    runtime: RuntimeConfig
    networks: Annotated[tuple[NetworkConfig, ...], Field(min_length=1)]
    volumes: tuple[VolumeConfig, ...]
    services: Annotated[tuple[ServiceConfig, ...], Field(min_length=1)]
    versions: ScenarioVersions
    seed: SeedConfig
    resources: ResourceLimits
    security: SecurityPolicy
    emulation: Annotated[tuple[EmulationPlan, ...], Field(min_length=1)]
    telemetry: Annotated[tuple[TelemetrySource, ...], Field(min_length=1)]
    detections: Annotated[tuple[DetectionRule, ...], Field(min_length=1)]
    ground_truth: GroundTruth
    benign_controls: Annotated[tuple[BenignControl, ...], Field(min_length=1)]
    assertions: Annotated[tuple[Assertion, ...], Field(min_length=1)]
    mappings: StandardsMappings

    @model_validator(mode="after")
    def validate_references(self) -> Self:
        errors: list[str] = []

        network_ids = _unique_ids(self.networks, "networks", errors)
        volume_ids = _unique_ids(self.volumes, "volumes", errors)
        service_ids = _unique_ids(self.services, "services", errors)
        _ensure_unique_values(
            [service.compose_service for service in self.services],
            "services.compose_service",
            errors,
        )

        for service in self.services:
            _require_subset(
                service.networks,
                network_ids,
                f"service '{service.id}' networks",
                errors,
            )
            _require_subset(
                service.volumes,
                volume_ids,
                f"service '{service.id}' volumes",
                errors,
            )

        version_service = self.versions.vulnerable.service
        if version_service not in service_ids:
            errors.append(f"versions reference unknown service '{version_service}'")

        emulation_ids = _unique_ids(self.emulation, "emulation", errors)
        for plan in self.emulation:
            _require_subset(plan.targets, service_ids, f"emulation '{plan.id}' targets", errors)

        telemetry_ids = _unique_ids(self.telemetry, "telemetry", errors)
        for source in self.telemetry:
            if source.service not in service_ids:
                errors.append(
                    f"telemetry source '{source.id}' references unknown service '{source.service}'"
                )

        detection_ids = _unique_ids(self.detections, "detections", errors)
        for detection in self.detections:
            _require_subset(
                detection.telemetry_sources,
                telemetry_ids,
                f"detection '{detection.id}' telemetry_sources",
                errors,
            )

        control_ids = _unique_ids(self.benign_controls, "benign_controls", errors)
        for control in self.benign_controls:
            _require_subset(
                control.targets,
                service_ids,
                f"benign control '{control.id}' targets",
                errors,
            )

        _unique_ids(self.assertions, "assertions", errors)
        self._validate_assertions(
            emulation_ids=emulation_ids,
            detection_ids=detection_ids,
            control_ids=control_ids,
            errors=errors,
        )

        if errors:
            raise ValueError("; ".join(errors))
        return self

    def _validate_assertions(
        self,
        *,
        emulation_ids: set[str],
        detection_ids: set[str],
        control_ids: set[str],
        errors: list[str],
    ) -> None:
        required_kinds = set(AssertionKind)
        present_kinds = {assertion.kind for assertion in self.assertions}
        missing_kinds = required_kinds - present_kinds
        if missing_kinds:
            formatted = ", ".join(sorted(kind.value for kind in missing_kinds))
            errors.append(f"assertions are missing required kinds: {formatted}")

        target_sets: dict[AssertionKind, set[str]] = {
            AssertionKind.VULNERABLE_BEHAVIOR_SUCCEEDS: emulation_ids,
            AssertionKind.PATCHED_BEHAVIOR_BLOCKED: emulation_ids,
            AssertionKind.DETECTION_MATCHES: detection_ids,
            AssertionKind.BENIGN_CONTROL_NO_ALERT: control_ids,
            AssertionKind.LEGITIMATE_BEHAVIOR_PRESERVED: control_ids,
            AssertionKind.CLEANUP_COMPLETE: {"runtime"},
        }
        for assertion in self.assertions:
            valid_targets = target_sets[assertion.kind]
            if assertion.target not in valid_targets:
                errors.append(
                    f"assertion '{assertion.id}' has invalid target '{assertion.target}' "
                    f"for kind '{assertion.kind.value}'"
                )

    @property
    def referenced_paths(self) -> tuple[str, ...]:
        """Return every static file referenced by this manifest."""

        paths = {
            self.runtime.definition,
            self.ground_truth.definition,
            *(plan.definition for plan in self.emulation),
            *(source.definition for source in self.telemetry),
            *(detection.rule for detection in self.detections),
            *(control.definition for control in self.benign_controls),
        }
        return tuple(sorted(paths))


def _unique_ids(
    items: Sequence[HasIdentifier],
    collection_name: str,
    errors: list[str],
) -> set[str]:
    identifiers = [item.id for item in items]
    _ensure_unique_values(identifiers, f"{collection_name}.id", errors)
    return set(identifiers)


def _ensure_unique_values(values: list[str], field_name: str, errors: list[str]) -> None:
    duplicates = sorted({value for value in values if values.count(value) > 1})
    if duplicates:
        errors.append(f"{field_name} contains duplicates: {', '.join(duplicates)}")


def _require_subset(
    references: tuple[str, ...],
    known_values: set[str],
    field_name: str,
    errors: list[str],
) -> None:
    unknown = sorted(set(references) - known_values)
    if unknown:
        errors.append(f"{field_name} contains unknown references: {', '.join(unknown)}")
