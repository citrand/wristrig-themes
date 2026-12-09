# WristRig Themes

Extra themes for [WristRig](https://github.com/citrand/wristrig), the SteamVR wrist overlay, and the
theme catalog WristRig reads to offer them in VR.

Each theme is a single `theme.json` rendered by the WristRig core. No code runs from a theme.

## Themes

Each theme starts from a situation or a look instead of a list of widgets, so they differ in shape
as well as colour.

| Folder | Name | Made for | Who it is for |
|---|---|---|---|
| `ink/` | Ink | wrist | Anyone whose style includes a tattoo. Fine-line work drawn straight onto the skin: the time in typewriter lettering between two ruled lines, moon phases above, the date below, nothing behind. The colour presets change the ink (the default is black, so pick White Ink or UV Glow in dark worlds). |
| `rosace/` | Rosace | wrist | Gothic and lolita outfits. A rose window drawn in light: fine concentric circles, a ring of beads, and the headset battery as the arc around the time. |
| `shippo/` | Shippo | wrist | Kimono and other Japanese dress. The time between two bands of the interlocking-circles pattern, with the date written the Japanese way. |
| `riot/` | Riot | wrist | Punk and street outfits. The time huge and printed twice, slightly off, on a solid slab of colour, with hard cut-corner boxes for buttons. |
| `festival/` | Festival | wrist | Festivals, live shows and loud outfits. A printed pass in a neon colour with the time on it in black; the tear-off tab opens the settings and the round snap opens your apps. |
| `cassette/` | Cassette | world | Retro looks and music lovers. A cassette tape with the time written on its label; the two reels open your apps and the settings, and the colour presets change the plastic shell. |
| `stamp/` | Stamp | world | Paper goods and classic looks. A postage stamp with the time as its printed value and today's date in the postmark; the colour presets change the ink. |
| `charm/` | Charm | wrist or world | Cute avatars and pastel outfits. A round charm trimmed with lace and a ribbon bow. |
| `ticket/` | Ticket | world or wrist | Lovers of paper goods. A boarding-pass stub whose tear-off end holds the buttons. |
| `instant/` | Instant | world, or held up in the hand | Anyone who wants to wear favourite pictures. An instant-photo print with the time written in the white margin. |
| `tape/` | Tape | world or wrist | Streetwear and sticker looks. A black label with a huge clock, a sticker button and strips of masking tape. |
| `nightlight/` | Nightlight | world (bedside) or head | People who sleep in VR. Huge dim red digits on nothing, and one tap to pause the music. |
| `booth/` | Booth | world | Music listeners and club worlds. The playing track and a big transport in front of a club backdrop; the volume is in the Apps window. Needs the Media app. |
| `on-air/` | On Air | world or head | Streamers. A tally sign, stream and record buttons and the session clock; scene switching and replay are in the Scenes window. Needs the OBS Remote app. |
| `handheld/` | Handheld | world, or held in the hand | Retro-game fans. A chunky coloured shell with a pea-green LCD. |

Rosace, Shippo and Riot are holograms: light projected over the back of the hand, with no body
and no card behind them. They are built from glowing lines, arcs and type that add their light
to whatever is behind, so they are at their best in dim and mid-bright worlds and get faint in
front of a white wall. The colour presets change the whole projection. Ink is a tattoo: ink
drawn straight onto the skin with nothing behind it. Each ink has its own edge (a pale one for
black, a dark one for white) so it stays readable in dark and bright worlds, and only UV Glow
shines. All four are read at arm's length at about 14 cm wide, have two large targets, and open
apps and settings as floating windows.

**Ink, Rosace, Shippo and Riot need the WristRig release after v0.1.13.** They use additive
light, glows, text outlines, `line` and `arc` nodes and per-preset palettes, which v0.1.13 and
earlier ignore; there the lines and arcs are missing and the lettering has no edge or light.

### Size standard

People set the panel anywhere from 8 cm to 30 cm wide, so every theme is judged at the smallest
size, as a share of its canvas width: text at least 2.5 %, the time and button labels at least
3 %, buttons at least 10 % both ways, and 1.5 % between two buttons. Lists, app grids and the
settings do not fit on a panel at that size, so every theme keeps its main panel to the time and
a few large buttons and opens apps and settings as floating windows. `scripts/check.py` fails a
theme that is below the standard. A text that carries no information can be marked
`"decorative": true` to be exempt; none of the bundled themes needs it.

### Fonts shipped with themes

Four themes carry their own lettering in a `fonts/` folder, each with its licence text next to
it. The font files are unmodified copies from the Google Fonts repository
(`github.com/google/fonts`). The MIT licence of this repository does not cover them.

| Theme | Font | Author | Licence | File |
|---|---|---|---|---|
| Ink | Special Elite | Astigmatic | Apache License 2.0 | `ink/fonts/LICENSE-SpecialElite.txt` |
| Rosace | Cinzel | Natanael Gama | SIL Open Font License 1.1 | `rosace/fonts/OFL-Cinzel.txt` |
| Shippo | Zen Antique (with Japanese glyphs, about 5.5 MB) | Yoshimichi Ohira | SIL Open Font License 1.1 | `shippo/fonts/OFL-ZenAntique.txt` |
| Riot | Anton | Vernon Adams | SIL Open Font License 1.1 | `riot/fonts/OFL-Anton.txt` |

The fixed words printed on Festival, Cassette and Stamp ("APPS", "SETTINGS" and so on) are part
of the pictures, drawn by `scripts/make_art.py` with fonts that ship with Windows.

All of them need **WristRig 0.1.10 or later**: their settings view is sized for the five fixed tabs
of the settings panel introduced in that version, and they use free placement (0.1.7+).

Every theme has five colour presets. The settings view of each theme has a **Next colour** button
to step through them.

### Pictures

Several themes are built around PNG files that sit next to `theme.json` (`instant/photo.png`,
`booth/backdrop.png`, `ticket/ticket.png`, `charm/lace.png` and so on). All of them were drawn for
this repository by `scripts/make_art.py`; none is a photograph or third-party artwork.

To use your own picture, replace the file and keep its name. WristRig stretches a picture to the
box the theme gives it (it does not crop), so keep the proportions of the file you replace.
Pictures are drawn only when WristRig renders with the GPU, which is the default.

**Instant** shows a slideshow: put `.png` / `.jpg` pictures of any shape into
`themes/instant/photos/` and it shows one at random, cropped to the square frame, and changes it
every minute (`interval_secs` on the image node). This needs a WristRig version with folder
pictures (newer than 0.1.12); older versions show `instant/photo.png` instead.

### Dates

The date follows the user's Date Format setting in every theme. Shippo asks for the Japanese form (`"date_format": "ja"`). Ticket and Handheld ask for the
`WED DEC 09` form (`"date_format": "en"`) because a boarding pass and a dot-matrix LCD read
wrong otherwise; the user can still override that with Theme Date Style.

## Getting a theme into WristRig

**From the catalog (in VR).** Open Settings → Catalog, press Refresh and install the theme. WristRig
downloads the theme's zip from this repository's latest release and unpacks it into
`themes/<id>/`. Then pick it under Settings → Display → Theme.

The catalog of this repository is:

```text
https://raw.githubusercontent.com/citrand/wristrig-themes/main/registry.json
```

**Straight from a checkout (to try a theme before it is released).** Copy the theme's folder,
for example `instant/`, into the `themes` folder next to `wristrig.exe`, so that
`themes/instant/theme.json` exists (with its pictures beside it). Then pick it under Settings → Display → Theme. If it is not in the list yet, restart WristRig.

**By hand from a release.** Download `wristrig-theme-<id>.zip` from the
[latest release](https://github.com/citrand/wristrig-themes/releases/latest), unpack it into a folder
named `<id>` inside the `themes` folder next to `wristrig.exe` (so that
`themes/<id>/theme.json` exists), then pick it under Settings → Display → Theme.

## Repository layout

```text
<id>/theme.json              one folder per theme; the folder name is the theme id
<id>/*.png                   pictures the theme draws
scripts/make_art.py          draws those pictures (needs Pillow)
registry.json                theme catalog read by WristRig
scripts/check.py             checks the catalog and the size standard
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
   with `theme.json` and its pictures at the root of the archive. Push the `registry.json` change to `main` only
   after the release is published, because WristRig reads the catalog straight from `main`.

Keep themes light: WristRig is a tool on the side of whatever runs in the headset. Motion is
limited to the short state and hover transitions the guide describes.

## License

MIT. See [LICENSE](LICENSE).
