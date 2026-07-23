from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from k0proof import ManifestLoadError, ManifestPathError, load_manifest
from k0proof.manifest.constants import MAX_MANIFEST_BYTES

FIXTURE_PACK = Path(__file__).parents[1] / "fixtures" / "valid-pack"


def test_load_manifest_validates_fixture_without_writing_files() -> None:
    before = _relative_file_list(FIXTURE_PACK)

    manifest = load_manifest(FIXTURE_PACK / "manifest.yml")

    assert manifest.id == "test-scenario"
    assert manifest.schema_version == "0.1"
    assert _relative_file_list(FIXTURE_PACK) == before


def test_load_manifest_rejects_missing_referenced_file(tmp_path: Path) -> None:
    pack = _copy_fixture_pack(tmp_path)
    (pack / "telemetry" / "application.yml").unlink()

    with pytest.raises(ManifestPathError, match="does not exist"):
        load_manifest(pack / "manifest.yml")


def test_load_manifest_rejects_referenced_symlink_outside_pack(tmp_path: Path) -> None:
    pack = _copy_fixture_pack(tmp_path)
    external_file = tmp_path / "outside.yml"
    external_file.write_text("outside: true\n", encoding="utf-8")
    telemetry_path = pack / "telemetry" / "application.yml"
    telemetry_path.unlink()
    telemetry_path.symlink_to(external_file)

    with pytest.raises(ManifestPathError, match="outside the Scenario Pack root"):
        load_manifest(pack / "manifest.yml")


def test_load_manifest_rejects_manifest_outside_explicit_pack_root(
    tmp_path: Path,
) -> None:
    manifest_path = tmp_path / "manifest.yml"
    manifest_path.write_text("{}\n", encoding="utf-8")
    pack_root = tmp_path / "pack"
    pack_root.mkdir()

    with pytest.raises(ManifestLoadError, match="inside the Scenario Pack root"):
        load_manifest(manifest_path, pack_root=pack_root)


def test_load_manifest_reports_missing_explicit_pack_root(tmp_path: Path) -> None:
    manifest_path = tmp_path / "manifest.yml"
    manifest_path.write_text("{}\n", encoding="utf-8")

    with pytest.raises(ManifestLoadError, match="Scenario Pack root does not exist"):
        load_manifest(
            manifest_path,
            pack_root=tmp_path / "missing-pack",
            check_referenced_paths=False,
        )


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("---\n{}\n---\n{}\n", "exactly one YAML document"),
        ("shared: &shared value\ncopy: *shared\n", "aliases are not supported"),
        ("id: one\nid: two\n", "duplicate key"),
        ("- not\n- a\n- mapping\n", "root must be a YAML mapping"),
        ("unsafe: !!python/object:builtins.object {}\n", "YAML is invalid"),
    ],
)
def test_load_manifest_rejects_unsafe_yaml(
    tmp_path: Path,
    source: str,
    message: str,
) -> None:
    manifest_path = tmp_path / "manifest.yml"
    manifest_path.write_text(source, encoding="utf-8")

    with pytest.raises(ManifestLoadError, match=message):
        load_manifest(manifest_path, check_referenced_paths=False)


def test_load_manifest_rejects_non_utf8_input(tmp_path: Path) -> None:
    manifest_path = tmp_path / "manifest.yml"
    manifest_path.write_bytes(b"\xff\xfe\x00")

    with pytest.raises(ManifestLoadError, match="UTF-8"):
        load_manifest(manifest_path, check_referenced_paths=False)


def test_load_manifest_rejects_oversized_input(tmp_path: Path) -> None:
    manifest_path = tmp_path / "manifest.yml"
    manifest_path.write_bytes(b"a" * (MAX_MANIFEST_BYTES + 1))

    with pytest.raises(ManifestLoadError, match="size limit"):
        load_manifest(manifest_path, check_referenced_paths=False)


def _copy_fixture_pack(tmp_path: Path) -> Path:
    destination = tmp_path / "pack"
    shutil.copytree(FIXTURE_PACK, destination)
    return destination


def _relative_file_list(root: Path) -> tuple[str, ...]:
    return tuple(sorted(str(path.relative_to(root)) for path in root.rglob("*") if path.is_file()))
