from __future__ import annotations

import importlib.util
import json
import shutil
from pathlib import Path

import pytest
from jsonschema import ValidationError

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("check_web", ROOT / "tools/check_web_publication.py")
assert SPEC is not None and SPEC.loader is not None
CHECK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CHECK)


@pytest.fixture
def publication(tmp_path):
    shutil.copytree(ROOT / ".web", tmp_path / ".web")
    return tmp_path


def update(root, change):
    path = root / ".web/publication.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    change(manifest)
    path.write_text(json.dumps(manifest), encoding="utf-8")


@pytest.mark.parametrize("field,value", [("schema", 2), ("unexpected", True), ("slug", "../x")])
def test_rejects_unknown_contract_and_invalid_route(publication, field, value):
    update(publication, lambda manifest: manifest.update({field: value}))
    with pytest.raises(ValidationError):
        CHECK.validate_publication(publication)


def test_requires_real_fallback_content(publication):
    update(publication, lambda manifest: manifest.update(default_locale="en"))
    with pytest.raises(ValueError, match="default_locale"):
        CHECK.validate_publication(publication)


def test_requires_matching_identity(publication):
    identity = publication / ".project/projectbench.json"
    identity.parent.mkdir()
    identity.write_text('{"id": "different"}', encoding="utf-8")
    with pytest.raises(ValueError, match="project_id"):
        CHECK.validate_publication(publication)


def test_rejects_missing_translation(publication):
    (publication / ".web/content/es/specs.md").unlink()
    with pytest.raises(FileNotFoundError):
        CHECK.validate_publication(publication)


def test_rejects_empty_translation(publication):
    (publication / ".web/content/es/specs.md").write_text("  ", encoding="utf-8")
    with pytest.raises(ValueError, match="empty content"):
        CHECK.validate_publication(publication)


def test_rejects_symlink_escape(publication):
    target = publication / "private.md"
    target.write_text("private", encoding="utf-8")
    content = publication / ".web/content/es/specs.md"
    content.unlink()
    try:
        content.symlink_to(target)
    except OSError:
        pytest.skip("symlink creation unavailable on this system")
    with pytest.raises(ValueError, match="confined"):
        CHECK.validate_publication(publication)


def test_accepts_sources_without_selected_release(publication):
    update(publication, lambda manifest: manifest["distribution"].update(selected_release=None))
    CHECK.validate_publication(publication)


def test_current_publication():
    CHECK.validate_publication(ROOT)
