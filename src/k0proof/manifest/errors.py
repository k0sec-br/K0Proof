"""Structured manifest errors intended for CLI and API consumers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pydantic import ValidationError


@dataclass(frozen=True, slots=True)
class ManifestIssue:
    """One actionable manifest validation issue."""

    location: str
    message: str
    code: str


class ManifestError(ValueError):
    """Base class for expected manifest failures."""


class ManifestLoadError(ManifestError):
    """Raised when a manifest cannot be read or parsed safely."""


class ManifestPathError(ManifestError):
    """Raised when a referenced pack path is missing or escapes its root."""


class ManifestValidationError(ManifestError):
    """Raised when parsed data does not satisfy the manifest contract."""

    def __init__(self, issues: tuple[ManifestIssue, ...]) -> None:
        self.issues = issues
        summary = "\n".join(
            f"- {issue.location}: {issue.message} [{issue.code}]" for issue in issues
        )
        super().__init__(f"Manifest validation failed:\n{summary}")

    @classmethod
    def from_pydantic(cls, error: ValidationError) -> ManifestValidationError:
        """Convert Pydantic details into stable, consumer-friendly issues."""

        issues = tuple(
            ManifestIssue(
                location=_format_location(detail["loc"]),
                message=str(detail["msg"]),
                code=str(detail["type"]),
            )
            for detail in error.errors(include_url=False, include_context=False)
        )
        return cls(issues)


def _format_location(location: tuple[int | str, ...]) -> str:
    if not location:
        return "<manifest>"

    parts: list[str] = []
    for component in location:
        if isinstance(component, int):
            parts.append(f"[{component}]")
        elif parts:
            parts.append(f".{component}")
        else:
            parts.append(component)
    return "".join(parts)


def validation_context(error: Exception) -> dict[str, Any]:
    """Return diagnostic metadata without serializing Pydantic input payloads."""

    if isinstance(error, ManifestValidationError):
        return {
            "error": type(error).__name__,
            "issues": [
                {
                    "location": issue.location,
                    "message": issue.message,
                    "code": issue.code,
                }
                for issue in error.issues
            ],
        }
    return {"error": type(error).__name__, "message": str(error)}
