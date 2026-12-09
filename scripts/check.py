#!/usr/bin/env python3
"""Check that every theme folder and the catalog (registry.json) agree,
and that every theme meets the size standard.

Run from the repository root: `python3 scripts/check.py`.
Exits with status 1 and a list of problems when something is wrong.

Size standard (WristRig SKIN_GUIDE, "Size Standard"). The wrist panel is shown
anywhere from 8 cm to 30 cm wide whatever its canvas, so sizes are judged as a
share of the canvas width:

* smallest text: 2.5 %
* text needed to use the panel (the time, button labels): 3 %
* buttons: 10 % in width and in height
* gap between two buttons: 1.5 %
* widget_embed, widget_grid, list and settings_panel draw their own small text,
  so they belong in a floating window, not on the main panel

A text that carries no information (a printed slogan, a row of ornaments) may
be smaller: mark it with `"decorative": true`. Use that sparingly.

Floating windows have their own width in metres. Inside them the bundled
themes use 18 px text and 48 px buttons on a 780 px canvas; the same share is
required of every window.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ZIP_SUFFIX = "/releases/latest/download/wristrig-theme-{id}.zip"

MIN_TEXT = 0.025
MIN_NEEDED_TEXT = 0.03
MIN_BUTTON = 0.10
MIN_GAP = 0.015
WINDOW_TEXT = 18 / 780
WINDOW_BUTTON = 48 / 780
WINDOW_GAP = 10 / 780
WINDOW_ONLY = ("widget_embed", "widget_grid", "list", "settings_panel")
EPS = 0.01  # sizes are whole pixels; do not fail on float dust


def default_label_size(height):
    """The core's label size for a button without `font_size`."""
    return 14.0 if height is None or height <= 56 else 16.0


def walk(node, ox=0.0, oy=0.0, placed=True, out=None):
    """Yield (node, absolute x, absolute y, position known) for a layout tree.

    Children with `x`/`y` are placed relative to their parent. Children laid
    out by a row or column have no fixed position, so only their sizes and
    the parent's `gap` can be checked.
    """
    if out is None:
        out = []
    if not isinstance(node, dict):
        return out
    has_pos = "x" in node and "y" in node
    x = ox + float(node.get("x", 0))
    y = oy + float(node.get("y", 0))
    known = placed and has_pos
    out.append((node, x, y, known))
    for child in node.get("children", []) or []:
        child_free = isinstance(child, dict) and "x" in child and "y" in child
        walk(child, x, y, (placed and (has_pos or node.get("_root", False))) and child_free, out)
    return out


def size_problems(folder, where, trees, width, window):
    """Problems of one surface (the main panel or one floating window)."""
    problems = []
    tag = f"{folder}/theme.json: {where}"
    min_text = (WINDOW_TEXT if window else MIN_TEXT) * width
    min_needed = (WINDOW_TEXT if window else MIN_NEEDED_TEXT) * width
    min_button = (WINDOW_BUTTON if window else MIN_BUTTON) * width
    min_gap = (WINDOW_GAP if window else MIN_GAP) * width
    for tree in trees:
        root = dict(tree)
        root["_root"] = True
        nodes = walk(root)
        buttons = []
        for node, x, y, known in nodes:
            kind = node.get("type")
            if kind == "text":
                if node.get("decorative"):
                    continue
                size = float(node.get("size", 14))
                text = str(node.get("text", ""))
                needed = "{time.hh" in text or "{time.h12" in text
                limit = min_needed if needed else min_text
                if size + EPS < limit:
                    problems.append(f"{tag}: text {text!r} is {size:g} px, needs {limit:.1f}")
            elif kind == "button":
                w, h = node.get("w"), node.get("h")
                label = str(node.get("label", ""))
                if w is None or h is None:
                    problems.append(f"{tag}: button {label!r} needs an explicit w and h")
                    continue
                if w + EPS < min_button or h + EPS < min_button:
                    problems.append(f"{tag}: button {label!r} is {w:g}x{h:g}, needs {min_button:.0f} both ways")
                if label.strip():
                    size = float(node.get("font_size", default_label_size(h)))
                    if size + EPS < min_needed:
                        problems.append(f"{tag}: button label {label!r} is {size:g} px, needs {min_needed:.1f}")
                if known:
                    buttons.append((label, x, y, x + w, y + h, node.get("visible_if")))
            elif kind == "favorites_bar" and not window:
                h = node.get("h")
                if h is None or h + EPS < min_button:
                    problems.append(f"{tag}: favorites_bar is {h} px high, needs {min_button:.0f}")
            elif kind in WINDOW_ONLY and not window:
                problems.append(f"{tag}: {kind} draws small text of its own; put it in a floating window")
            if kind in ("row", "col") and "gap" in node:
                inner = [c for c in node.get("children", []) if isinstance(c, dict) and c.get("type") == "button" and "x" not in c]
                if len(inner) > 1 and float(node["gap"]) + EPS < min_gap:
                    problems.append(f"{tag}: buttons in a {kind} are {node['gap']:g} px apart, need {min_gap:.1f}")
        for i, a in enumerate(buttons):
            for b in buttons[i + 1:]:
                if a[5] and b[5] and a[5] != b[5] and a[5].lstrip("!") == b[5].lstrip("!"):
                    continue  # shown under opposite conditions, never together
                dx = max(b[1] - a[3], a[1] - b[3])
                dy = max(b[2] - a[4], a[2] - b[4])
                gap = max(dx, dy)
                if gap + EPS < min_gap:
                    problems.append(f"{tag}: buttons {a[0]!r} and {b[0]!r} are {gap:g} px apart, need {min_gap:.1f}")
    return problems


def theme_size_problems(folder, manifest):
    problems = []
    width = float(manifest.get("canvas", {}).get("width", 0) or 0)
    if width <= 0:
        return [f"{folder}/theme.json: canvas.width is missing"]
    trees = [manifest.get("root", {})] + list(manifest.get("states", {}).values())
    problems += size_problems(folder, "main panel", trees, width, False)
    for win_id, win in (manifest.get("windows") or {}).items():
        win_width = float(win.get("canvas", {}).get("width", 0) or 0)
        if win_width <= 0:
            problems.append(f"{folder}/theme.json: window {win_id}: canvas.width is missing")
            continue
        win_trees = [win.get("root", {})] + list(win.get("states", {}).values())
        problems += size_problems(folder, f"window {win_id}", win_trees, win_width, True)
    return problems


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
        if manifest.get("id") == "safe-mode":
            problems.append(f"{folder}/theme.json: the id 'safe-mode' is reserved for the core")
        problems += theme_size_problems(folder, manifest)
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
        if not str(entry.get("zip_url", "")).endswith(ZIP_SUFFIX.format(id=theme_id)):
            problems.append(f"registry.json: {theme_id}: unexpected zip_url")
    for theme_id in themes:
        if theme_id not in listed:
            problems.append(f"registry.json: theme folder {theme_id!r} is not listed")

    for line in problems:
        print(f"ERROR {line}".encode("ascii", "backslashreplace").decode("ascii"))
    if not problems:
        print(f"OK {len(themes)} themes, catalog in sync, size standard met")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
