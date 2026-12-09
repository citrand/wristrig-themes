#!/usr/bin/env python3
"""Check that every theme folder and the catalog (registry.json) agree.

Run from the repository root: `python3 scripts/check.py`.
Exits with status 1 and a list of problems when something is inconsistent.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ZIP_URL = "https://github.com/citrand/wristrig-themes/releases/latest/download/wristrig-theme-{id}.zip"


def main() -> int:
    problems = []
    themes = {}
    for manifest_path in sorted(ROOT.glob("*/theme.json")):
        folder = manifest_path.parent.name
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except ValueError as err:
            problems.append(f"{folder}/theme.json: not valid JSON ({err})")
            continue
        if manifest.get("id") != folder:
            problems.append(f"{folder}/theme.json: id {manifest.get('id')!r} must equal the folder name")
        for key in ("name", "version", "min_wristrig_version", "root", "states", "colors"):
            if key not in manifest:
                problems.append(f"{folder}/theme.json: missing {key!r}")
        colors = manifest.get("colors", {})
        if manifest.get("default_color") not in colors:
            problems.append(f"{folder}/theme.json: default_color is not one of colors")
        if manifest.get("default_state") not in manifest.get("states", {}):
            problems.append(f"{folder}/theme.json: default_state is not one of states")
        themes[folder] = manifest

    registry = json.loads((ROOT / "registry.json").read_text(encoding="utf-8"))
    listed = {}
    for entry in registry.get("themes", []):
        theme_id = entry.get("id")
        listed[theme_id] = entry
        manifest = themes.get(theme_id)
        if manifest is None:
            problems.append(f"registry.json: {theme_id!r} has no theme folder")
            continue
        if entry.get("kind") != "theme":
            problems.append(f"registry.json: {theme_id}: kind must be 'theme'")
        for key in ("name", "version", "min_wristrig_version"):
            if entry.get(key) != manifest.get(key):
                problems.append(
                    f"registry.json: {theme_id}: {key} {entry.get(key)!r} differs from theme.json {manifest.get(key)!r}"
                )
        if entry.get("zip_url") != ZIP_URL.format(id=theme_id):
            problems.append(f"registry.json: {theme_id}: unexpected zip_url")
    for theme_id in themes:
        if theme_id not in listed:
            problems.append(f"registry.json: theme folder {theme_id!r} is not listed")

    for line in problems:
        print(f"ERROR {line}")
    if not problems:
        print(f"OK {len(themes)} themes, catalog in sync")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
