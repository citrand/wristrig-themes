# WristRig Themes

Extra themes for [WristRig](https://github.com/citrand/wristrig), the SteamVR wrist overlay, and the
theme catalog WristRig reads to offer them in VR.

Each theme is a single `theme.json` rendered by the WristRig core. No code runs from a theme.

## Themes

| Folder | Name | What it looks like |
|---|---|---|
| `paper-slate/` | Paper Slate | Light theme. One flat sheet of warm paper, ink-coloured text, an editorial header and underlined tabs. |
| `bento/` | Bento | Dark lunch-box home screen made of freely placed tiles: clock, batteries, favourites, now playing, notifications. Apps and Settings open from their own tiles. |
| `pocket/` | Pocket | Tall phone-shaped panel in soft pastels, with a status line on top and a navigation bar at the bottom. |
| `dial/` | Dial | Round night-sky watch face with battery rings. Apps and Settings open under it, or a floating tablet opens in front of you with the home screen, all apps and settings. |
| `slim-bar/` | Slim Bar | A thin smoked-glass strip (clock, batteries, favourites). Apps and Settings drop down only when asked for. |

All five need **WristRig 0.1.10 or later**: their settings view is sized for the five fixed tabs of
the settings panel introduced in that version, and Bento uses free placement (0.1.7+).

Every theme has five colour presets. The settings view of each theme has a **Next colour** button
to step through them and a **Next theme** button to step through the installed themes.

## Getting a theme into WristRig

**From the catalog (in VR).** Open Settings → Catalog, press Refresh and install the theme. WristRig
downloads the theme's zip from this repository's latest release and unpacks it into
`themes/<id>/`. Then pick it under Settings → Display → Theme.

The catalog of this repository is:

```text
https://raw.githubusercontent.com/citrand/wristrig-themes/main/registry.json
```

**Straight from a checkout (to try a theme before it is released).** Copy the theme's folder,
for example `bento/`, into the `themes` folder next to `wristrig.exe`, so that
`themes/bento/theme.json` exists. Then pick it under Settings → Display → Theme, or step to it
with a theme's **Next theme** button. If it is not in the list yet, restart WristRig.

**By hand from a release.** Download `wristrig-theme-<id>.zip` from the
[latest release](https://github.com/citrand/wristrig-themes/releases/latest), unpack it into a folder
named `<id>` inside the `themes` folder next to `wristrig.exe` (so that
`themes/<id>/theme.json` exists), then pick it under Settings → Display → Theme.

## Repository layout

```text
<id>/theme.json              one folder per theme; the folder name is the theme id
registry.json                theme catalog read by WristRig
scripts/check.py             checks that theme folders and the catalog agree
.github/workflows/release.yml  zips every theme and publishes a release on a v* tag
```

`registry.json` lists every theme with `kind`, `id`, `name`, `version`, `description`,
`min_wristrig_version`, `zip_url` and `sha256`. `zip_url` points at the asset of the latest
release, so `sha256` is left empty (WristRig skips the check for an empty value); the checksums of
each release are published next to the zips in `SHA256SUMS.txt`.

## Changing or adding a theme

The format is described in the
[Theme & Skin Authoring Guide](https://github.com/citrand/wristrig/blob/main/docs/SKIN_GUIDE.md).
[WristRig Theme Studio](https://github.com/citrand/wristrig-theme-studio) edits the same files
visually.

1. Edit `<id>/theme.json` (or add a new folder whose name equals the theme's `id`).
2. Raise `version` in `theme.json` and set the same `version` in `registry.json`
   (add an entry there for a new theme).
3. Run `python scripts/check.py`.
4. Try it: copy the folder into WristRig's `themes` folder. With `"hot_reload": true` in
   `wristrig.json` a saved `theme.json` is reloaded within about a second.
5. Release: push a `v*` tag. The workflow publishes one `wristrig-theme-<id>.zip` per theme,
   with `theme.json` at the root of the archive. Push the `registry.json` change to `main` only
   after the release is published, because WristRig reads the catalog straight from `main`.

Keep themes light: WristRig is a tool on the side of whatever runs in the headset. Motion is
limited to the short state and hover transitions the guide describes.

## License

MIT. See [LICENSE](LICENSE).
