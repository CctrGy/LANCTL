"""Validate preparatory Victor.dev sources without importing or publishing them."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError, ValidationError

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = ROOT / ".web/publication.schema.json"


def validate_publication(root: Path) -> None:
    web = (root / ".web").resolve(strict=True)
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    manifest = json.loads((web / "publication.json").read_text(encoding="utf-8"))
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(manifest)
    if manifest["default_locale"] not in manifest["locales"]:
        raise ValueError("default_locale must identify a declared locale")
    identity = root / ".project/projectbench.json"
    if identity.exists():
        project = json.loads(identity.read_text(encoding="utf-8"))
        if project.get("id") != manifest["project_id"]:
            raise ValueError("project_id differs from .project/projectbench.json id")
    paths = [manifest["assets"]["icon"]]
    paths.extend(item["path"] for item in manifest["assets"]["screenshots"])
    for locale, content in manifest["locales"].items():
        for field in ("overview", "specs", "installation"):
            relative = content[field]
            if not relative.startswith(f"content/{locale}/"):
                raise ValueError(f"{relative}: content must belong to its declared locale")
            paths.append(relative)
    for relative in paths:
        target = (web / relative).resolve(strict=True)
        if not target.is_relative_to(web) or not target.is_file():
            raise ValueError(f"{relative}: expected a file confined to .web/")
        if target.stat().st_size == 0:
            raise ValueError(f"{relative}: empty public resource")
        if relative.endswith(".md") and not target.read_text(encoding="utf-8").strip():
            raise ValueError(f"{relative}: empty content")


def main() -> int:
    try:
        validate_publication(ROOT)
    except (OSError, ValueError, RuntimeError, SchemaError, ValidationError) as error:
        print(f"Public sources invalid: {error}", file=sys.stderr)
        return 1
    print("Public sources verified; no pages imported or published.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
