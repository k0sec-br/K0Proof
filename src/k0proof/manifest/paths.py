"""Pack-relative path validation and confinement."""

from __future__ import annotations

import re
from pathlib import Path, PurePosixPath

from k0proof.manifest.errors import ManifestPathError

PORTABLE_PATH_SEGMENT = re.compile(r"^[A-Za-z0-9._-]+$")


def validate_pack_path(value: str) -> str:
    """Validate the portable lexical form of a path stored in a manifest."""

    if not value or value.strip() != value:
        raise ValueError("must be a non-empty path without surrounding whitespace")
    if "\x00" in value:
        raise ValueError("must not contain NUL bytes")
    if "\\" in value:
        raise ValueError("must use forward slashes for portable pack-relative paths")

    path = PurePosixPath(value)
    if path.is_absolute():
        raise ValueError("must be relative to the Scenario Pack root")

    segments = value.split("/")
    if any(segment in {"", ".", ".."} for segment in segments):
        raise ValueError("must not contain empty, current-directory, or parent-directory segments")
    if any(PORTABLE_PATH_SEGMENT.fullmatch(segment) is None for segment in segments):
        raise ValueError(
            "must contain only portable ASCII letters, digits, dots, underscores, "
            "hyphens, and forward slashes"
        )
    return value


def resolve_pack_file(pack_root: Path, relative_path: str) -> Path:
    """Resolve an existing file and prove that it remains inside the pack root."""

    root = pack_root.resolve(strict=True)
    candidate = (root / relative_path).resolve(strict=False)

    if not candidate.is_relative_to(root):
        raise ManifestPathError(
            f"Referenced path '{relative_path}' resolves outside the Scenario Pack root."
        )
    if not candidate.exists():
        raise ManifestPathError(f"Referenced path '{relative_path}' does not exist.")

    resolved = candidate.resolve(strict=True)
    if not resolved.is_relative_to(root):
        raise ManifestPathError(
            f"Referenced path '{relative_path}' follows a symlink outside the Scenario Pack root."
        )
    if not resolved.is_file():
        raise ManifestPathError(f"Referenced path '{relative_path}' must be a regular file.")
    return resolved
