"""Export the committed JSON Schema from the Pydantic contract."""

from __future__ import annotations

import json
from pathlib import Path

from k0proof.manifest.constants import SUPPORTED_SCHEMA_VERSION
from k0proof.manifest.schema import build_manifest_json_schema

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = REPOSITORY_ROOT / "schema" / f"manifest-v{SUPPORTED_SCHEMA_VERSION}.json"


def main() -> None:
    """Write a stable, human-reviewable JSON Schema file."""

    schema = build_manifest_json_schema()
    serialized = json.dumps(schema, indent=2, sort_keys=True, ensure_ascii=False)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(f"{serialized}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
