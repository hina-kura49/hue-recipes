#!/usr/bin/env python3
"""Validate every recipe in recipes/ against schema/recipe.schema.json and write index.json.

Usage: python3 scripts/build_index.py [--check]
  --check  only validate and verify that index.json is up to date (exit 1 otherwise)

Needs the `jsonschema` package (pip install jsonschema). Recipes are data only: this script never runs
anything from them.
"""
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RECIPES = ROOT / "recipes"
SCHEMA = ROOT / "schema" / "recipe.schema.json"
INDEX = ROOT / "index.json"
MAX_BYTES = 32 * 1024


def main() -> int:
    try:
        import jsonschema
    except ImportError:
        print("pip install jsonschema", file=sys.stderr)
        return 2
    check_only = "--check" in sys.argv
    schema = json.loads(SCHEMA.read_text())
    validator = jsonschema.Draft202012Validator(schema)
    entries, errors, seen = [], [], set()
    for path in sorted(RECIPES.glob("*.json")):
        raw = path.read_bytes()
        rel = path.relative_to(ROOT).as_posix()
        if len(raw) > MAX_BYTES:
            errors.append(f"{rel}: larger than {MAX_BYTES // 1024} KB")
            continue
        try:
            recipe = json.loads(raw)
        except json.JSONDecodeError as e:
            errors.append(f"{rel}: not JSON ({e})")
            continue
        problems = sorted(validator.iter_errors(recipe), key=lambda e: list(e.path))
        for p in problems:
            where = "/".join(str(x) for x in p.path) or "(root)"
            errors.append(f"{rel}: {where}: {p.message}")
        if problems:
            continue
        bundle_id = recipe["bundleID"]
        if path.name != f"{bundle_id}.json":
            errors.append(f"{rel}: file name must be {bundle_id}.json")
            continue
        if bundle_id in seen:
            errors.append(f"{rel}: duplicate bundle ID")
            continue
        seen.add(bundle_id)
        entry = {
            "bundleID": bundle_id,
            "name": recipe.get("name", bundle_id),
            "revision": recipe.get("revision", 1),
            "path": rel,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw),
        }
        for key in ("author", "notes", "minHueVersion"):
            if key in recipe:
                entry[key] = recipe[key]
        style = recipe.get("recommended", {}).get("style")
        if style:
            entry["recommendedStyle"] = style
        entries.append(entry)

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    index = {"format": "hue-recipe-index", "version": 1, "recipes": entries}
    text = json.dumps(index, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    if check_only:
        current = INDEX.read_text() if INDEX.exists() else ""
        if current != text:
            print("index.json is out of date: run python3 scripts/build_index.py", file=sys.stderr)
            return 1
        print(f"ok: {len(entries)} recipes, index.json up to date")
        return 0
    INDEX.write_text(text)
    print(f"wrote index.json with {len(entries)} recipes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
