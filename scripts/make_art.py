#!/usr/bin/env python3
"""Generate the pictures the themes ship with.

Everything here is drawn from shapes, gradients and noise: no photographs, no third-party art.
Run from the repository root: `python scripts/make_art.py` (needs Pillow).
"""
import math
import pathlib
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
SS = 3  # supersampling factor


def canvas(w, h, color=(0, 0, 0, 0)):
    return Image.new("RGBA", (w * SS, h * SS), color)


def finish(img, w, h, path):
    out = img.resize((w, h), Image.LANCZOS)
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path, optimize=True)
    print(f"{path.relative_to(ROOT).as_posix()}  {w}x{h}")


def vgradient(w, h, stops):
    """Vertical gradient from a list of (position 0..1, (r, g, b))."""
    img = Image.new("RGB", (1, h))
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
            if p0 <= t <= p1:
                k = (t - p0) / max(1e-6, p1 - p0)
                px[0, y] = tuple(round(c0[i] + (c1[i] - c0[i]) * k) for i in range(3))
                break
    return img.resize((w, h))


def instant_photo():
    """Placeholder picture for the Instant theme: dusk over layered hills."""
    w = h = 880
    rnd = random.Random(7)
    sky = vgradient(w, h, [(0, (24, 20, 58)), (0.38, (92, 48, 110)), (0.62, (232, 112, 96)), (0.78, (255, 196, 128)), (1, (255, 226, 170))])
    img = sky.convert("RGBA")
    d = ImageDraw.Draw(img)
    for _ in range(140):
        x, y = rnd.randrange(w), rnd.randrange(int(h * 0.45))
        a = rnd.randrange(80, 230)
        r = rnd.choice([1, 1, 1, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 235, a))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([w * 0.62 - 190, h * 0.66 - 190, w * 0.62 + 190, h * 0.66 + 190], fill=(255, 230, 170, 120))
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    img = Image.alpha_composite(img, glow)
    d = ImageDraw.Draw(img)
    d.ellipse([w * 0.62 - 64, h * 0.66 - 64, w * 0.62 + 64, h * 0.66 + 64], fill=(255, 244, 214, 255))
    layers = [(0.70, (150, 70, 110), 46, 0.011), (0.78, (104, 48, 96), 60, 0.008), (0.86, (62, 32, 76), 44, 0.013), (0.93, (30, 18, 46), 30, 0.02)]
    for base, col, amp, freq in layers:
        ph = rnd.random() * 6
        pts = [(0, h)]
        for x in range(0, w + 8, 8):
            y = h * base + math.sin(x * freq + ph) * amp + math.sin(x * freq * 2.7 + ph * 2) * amp * 0.35
            pts.append((x, y))
        pts.append((w, h))
        d.polygon(pts, fill=col + (255,))
    # a few pines on the nearest ridge
    for x in range(40, w, 70):
        x += rnd.randrange(-18, 18)
        top = h * 0.93 - rnd.randrange(40, 100)
        d.polygon([(x, top), (x - 18, h * 0.96), (x + 18, h * 0.96)], fill=(18, 12, 32, 255))
    path = ROOT / "instant" / "photo.png"
    img.convert("RGB").save(path, optimize=True)
    print("instant/photo.png  880x880")


def _save_photo(img, name):
    path = ROOT / "instant" / "photos" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(path, optimize=True)
    print(f"instant/photos/{name}  {img.size[0]}x{img.size[1]}")


def instant_photos():
    """Placeholder pictures for the Instant slideshow. Drop your own into instant/photos/."""
    w = h = 660
    # 1: the dusk picture, smaller
    (ROOT / "instant" / "photos").mkdir(parents=True, exist_ok=True)
    Image.open(ROOT / "instant" / "photo.png").resize((w, h), Image.LANCZOS).save(ROOT / "instant" / "photos" / "01-dusk.png", optimize=True)
    print("instant/photos/01-dusk.png  660x660")
    # 2: noon sea with a sail
    rnd = random.Random(11)
    img = vgradient(w, h, [(0, (58, 140, 226)), (0.55, (170, 220, 250)), (0.56, (30, 120, 170)), (1, (12, 60, 110))]).convert("RGBA")
    d = ImageDraw.Draw(img)
    d.ellipse([70, 60, 170, 160], fill=(255, 250, 220, 255))
    for cx, cy, r in [(430, 130, 46), (480, 120, 60), (540, 136, 42), (240, 220, 30), (275, 212, 40), (315, 224, 28)]:
        d.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6], fill=(255, 255, 255, 235))
    for _ in range(90):
        x, y = rnd.randrange(w), rnd.randrange(int(h * 0.58), h)
        ln = rnd.randrange(10, 46)
        d.line([x, y, x + ln, y], fill=(255, 255, 255, rnd.randrange(40, 130)), width=2)
    d.polygon([(330, 250), (330, 372), (420, 372)], fill=(255, 255, 255, 255))
    d.polygon([(322, 270), (322, 372), (262, 372)], fill=(255, 120, 90, 255))
    d.polygon([(250, 380), (440, 380), (410, 404), (280, 404)], fill=(60, 40, 40, 255))
    _save_photo(img, "02-sea.png")
    # 3: night city
    rnd = random.Random(23)
    img = vgradient(w, h, [(0, (8, 10, 34)), (0.7, (40, 30, 90)), (1, (120, 60, 120))]).convert("RGBA")
    d = ImageDraw.Draw(img)
    for _ in range(120):
        x, y = rnd.randrange(w), rnd.randrange(int(h * 0.5))
        d.point((x, y), fill=(255, 255, 240, rnd.randrange(90, 255)))
    d.ellipse([470, 70, 560, 160], fill=(250, 240, 210, 255))
    x = 0
    while x < w:
        bw = rnd.randrange(44, 96)
        top = rnd.randrange(int(h * 0.32), int(h * 0.72))
        d.rectangle([x, top, x + bw - 4, h], fill=(14, 14, 30, 255))
        for wy in range(top + 10, h - 8, 18):
            for wx in range(x + 8, x + bw - 12, 14):
                if rnd.random() < 0.45:
                    d.rectangle([wx, wy, wx + 6, wy + 9], fill=rnd.choice([(255, 214, 120, 255), (255, 240, 190, 255), (120, 220, 255, 255)]))
        x += bw
    _save_photo(img, "03-city.png")
    # 4: balloons over a meadow
    rnd = random.Random(31)
    img = vgradient(w, h, [(0, (120, 196, 250)), (0.7, (226, 244, 252)), (0.71, (120, 190, 90)), (1, (50, 130, 60))]).convert("RGBA")
    d = ImageDraw.Draw(img)
    for cx, cy, r, col in [(180, 200, 78, (240, 80, 90)), (400, 130, 58, (250, 190, 60)), (520, 270, 46, (140, 100, 230)), (300, 330, 34, (60, 180, 170))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r * 1.15], fill=col + (255,))
        d.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r * 1.15], fill=tuple(min(255, c + 40) for c in col) + (255,))
        d.line([cx - r * 0.5, cy + r * 1.0, cx - r * 0.14, cy + r * 1.5], fill=(70, 50, 40, 255), width=2)
        d.line([cx + r * 0.5, cy + r * 1.0, cx + r * 0.14, cy + r * 1.5], fill=(70, 50, 40, 255), width=2)
        d.rectangle([cx - r * 0.16, cy + r * 1.5, cx + r * 0.16, cy + r * 1.72], fill=(120, 80, 50, 255))
    for _ in range(260):
        x, y = rnd.randrange(w), rnd.randrange(int(h * 0.74), h)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=rnd.choice([(255, 255, 255, 255), (255, 220, 90, 255), (250, 140, 170, 255)]))
    _save_photo(img, "04-balloons.png")
    # 5: snowy peaks
    rnd = random.Random(41)
    img = vgradient(w, h, [(0, (250, 170, 150)), (0.5, (250, 220, 200)), (1, (200, 220, 250))]).convert("RGBA")
    d = ImageDraw.Draw(img)
    for px, py, half, col in [(150, 250, 260, (110, 120, 170)), (470, 180, 300, (80, 92, 150)), (330, 330, 240, (56, 66, 120))]:
        d.polygon([(px, py), (px - half, h), (px + half, h)], fill=col + (255,))
        d.polygon([(px, py), (px - half * 0.22, py + (h - py) * 0.22), (px - half * 0.05, py + (h - py) * 0.17), (px + half * 0.08, py + (h - py) * 0.25), (px + half * 0.22, py + (h - py) * 0.22)], fill=(255, 255, 255, 255))
    d.rectangle([0, int(h * 0.86), w, h], fill=(244, 248, 255, 255))
    for x in range(20, w, 52):
        x += rnd.randrange(-14, 14)
        base = h * 0.9 + rnd.randrange(-10, 20)
        d.polygon([(x, base - 70), (x - 20, base), (x + 20, base)], fill=(30, 70, 70, 255))
    _save_photo(img, "05-peaks.png")


def tape_strip(path, w, h, angle, tint, seed):
    """A strip of masking tape with torn ends, drawn at an angle."""
    rnd = random.Random(seed)
    L, T = int(w * 0.92), int(h * 0.42)
    strip = Image.new("RGBA", (L * SS, T * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(strip)
    left = [(rnd.randrange(0, 10) * SS, y) for y in range(0, T * SS + 1, 4 * SS)]
    right = [(L * SS - rnd.randrange(0, 10) * SS, y) for y in range(T * SS, -1, -4 * SS)]
    d.polygon(left + right, fill=tint)
    for _ in range(14):  # faint paper fibres along the strip
        y = rnd.randrange(T * SS)
        d.line([(0, y), (L * SS, y + rnd.randrange(-4, 4))], fill=(255, 255, 255, rnd.randrange(10, 28)), width=SS)
    d.line([(0, 2 * SS), (L * SS, 2 * SS)], fill=(255, 255, 255, 70), width=SS)
    strip = strip.rotate(angle, expand=True, resample=Image.BICUBIC)
    img = canvas(w, h)
    img.alpha_composite(strip, ((img.width - strip.width) // 2, (img.height - strip.height) // 2))
    finish(img, w, h, path)


def tape_burst():
    """Starburst price sticker outline for the Tape theme."""
    w = h = 150
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    cx = cy = w * SS / 2
    pts = []
    n = 16
    for i in range(n * 2):
        r = (w * SS / 2 - 4 * SS) * (1.0 if i % 2 == 0 else 0.82)
        a = math.pi * i / n
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    d.polygon(pts, fill=(11, 11, 11, 255))
    pts2 = [((x - cx) * 0.93 + cx, (y - cy) * 0.93 + cy) for x, y in pts]
    d.polygon(pts2, fill=(242, 240, 233, 255))
    finish(img, w, h, "tape/burst.png")


def booth_backdrop():
    """Club backdrop for the Booth theme: light beams over a dark floor grid."""
    w, h = 760, 400
    base = vgradient(w * SS, h * SS, [(0, (10, 4, 22)), (0.55, (30, 8, 52)), (1, (8, 4, 16))]).convert("RGBA")
    beams = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(beams)
    for x0, spread, col in [(0.12, 0.30, (255, 60, 170)), (0.50, 0.42, (120, 80, 255)), (0.88, 0.30, (40, 220, 255))]:
        d.polygon([(w * SS * x0, -20), (w * SS * (x0 - spread), h * SS), (w * SS * (x0 + spread), h * SS)], fill=col + (38,))
        d.polygon([(w * SS * x0, -20), (w * SS * (x0 - spread * 0.35), h * SS), (w * SS * (x0 + spread * 0.35), h * SS)], fill=col + (40,))
    beams = beams.filter(ImageFilter.GaussianBlur(14 * SS))
    img = Image.alpha_composite(base, beams)
    d = ImageDraw.Draw(img)
    horizon = int(h * SS * 0.80)
    for i in range(1, 9):
        y = horizon + int((h * SS - horizon) * (i / 8) ** 1.8)
        d.line([(0, y), (w * SS, y)], fill=(190, 120, 255, 46), width=SS)
    for i in range(-12, 13):
        d.line([(w * SS / 2 + i * 26 * SS, horizon), (w * SS / 2 + i * 120 * SS, h * SS)], fill=(190, 120, 255, 40), width=SS)
    # rounded corners so the picture needs no clipping by the renderer
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, img.width - 1, img.height - 1], radius=28 * SS, fill=255)
    img.putalpha(mask)
    finish(img, w, h, "booth/backdrop.png")


def booth_record():
    """Vinyl record for the Booth theme."""
    w = h = 220
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    c = w * SS / 2
    d.ellipse([2 * SS, 2 * SS, w * SS - 2 * SS, h * SS - 2 * SS], fill=(12, 10, 16, 255), outline=(70, 60, 90, 255), width=SS)
    for r in range(46, 104, 4):
        d.ellipse([c - r * SS, c - r * SS, c + r * SS, c + r * SS], outline=(46, 40, 58, 255), width=1)
    shine = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shine)
    sd.pieslice([8 * SS, 8 * SS, w * SS - 8 * SS, h * SS - 8 * SS], 200, 232, fill=(255, 255, 255, 30))
    sd.pieslice([8 * SS, 8 * SS, w * SS - 8 * SS, h * SS - 8 * SS], 20, 52, fill=(255, 255, 255, 22))
    hole = Image.new("L", img.size, 255)
    ImageDraw.Draw(hole).ellipse([c - 42 * SS, c - 42 * SS, c + 42 * SS, c + 42 * SS], fill=0)
    shine.putalpha(ImageChops.multiply(shine.getchannel("A"), hole))
    img = Image.alpha_composite(img, shine.filter(ImageFilter.GaussianBlur(2 * SS)))
    d = ImageDraw.Draw(img)
    d.ellipse([c - 40 * SS, c - 40 * SS, c + 40 * SS, c + 40 * SS], fill=(236, 232, 244, 255))
    d.ellipse([c - 5 * SS, c - 5 * SS, c + 5 * SS, c + 5 * SS], fill=(12, 10, 16, 255))
    finish(img, w, h, "booth/record.png")


def ticket_body():
    """Ticket stub for the Ticket theme: notched edges, a perforation and a barcode."""
    w, h = 740, 260
    rnd = random.Random(21)
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    paper = (246, 238, 220, 255)
    ink = (38, 48, 84, 255)
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=14 * SS, fill=paper)
    perf = 548
    cut = Image.new("L", img.size, 255)
    cd = ImageDraw.Draw(cut)
    for cy in (0, h):  # semicircular notches where the stub tears off
        cd.ellipse([(perf - 13) * SS, (cy - 13) * SS, (perf + 13) * SS, (cy + 13) * SS], fill=0)
    for cy in range(22, h, 26):  # scalloped left edge
        cd.ellipse([-9 * SS, (cy - 7) * SS, 7 * SS, (cy + 7) * SS], fill=0)
    img.putalpha(ImageChops.multiply(img.getchannel("A"), cut))
    d = ImageDraw.Draw(img)
    for y in range(20, h - 16, 12):
        d.line([(perf * SS, y * SS), (perf * SS, (y + 6) * SS)], fill=(38, 48, 84, 120), width=SS)
    d.rounded_rectangle([18 * SS, 12 * SS, (perf - 14) * SS, (h - 12) * SS], radius=8 * SS, outline=(38, 48, 84, 90), width=SS)
    d.line([(18 * SS, 52 * SS), ((perf - 14) * SS, 52 * SS)], fill=(38, 48, 84, 90), width=SS)
    x = 34
    while x < perf - 150:  # barcode along the bottom
        bw = rnd.choice([1, 1, 2, 3])
        d.rectangle([x * SS, (h - 50) * SS, (x + bw) * SS, (h - 24) * SS], fill=ink)
        x += bw + rnd.choice([1, 2, 2, 3])
    finish(img, w, h, "ticket/ticket.png")


def ticket_receipt_edge():
    """Zigzag paper edge drawn under the receipt of the Ticket theme."""
    w, h = 740, 14
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    pts = [(0, 0)]
    step = 14
    for i, x in enumerate(range(0, w + step, step)):
        pts.append((x * SS, (h if i % 2 else 2) * SS))
    pts.append((w * SS, 0))
    d.polygon(pts, fill=(246, 238, 220, 255))
    finish(img, w, h, "ticket/edge.png")


def charm_lace():
    """Scalloped lace ring that sits on top of the Charm theme's round face."""
    w = h = 340
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    c = w * SS / 2
    n = 28
    ring_r = 150 * SS
    white = (255, 252, 250, 255)
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = c + math.cos(a) * ring_r, c + math.sin(a) * ring_r
        d.ellipse([x - 19 * SS, y - 19 * SS, x + 19 * SS, y + 19 * SS], fill=white)
    d.ellipse([c - ring_r, c - ring_r, c + ring_r, c + ring_r], fill=white)
    hole = Image.new("L", img.size, 255)
    hd = ImageDraw.Draw(hole)
    hd.ellipse([c - 132 * SS, c - 132 * SS, c + 132 * SS, c + 132 * SS], fill=0)
    for i in range(n):  # eyelets
        a = 2 * math.pi * (i + 0.0) / n
        x, y = c + math.cos(a) * 152 * SS, c + math.sin(a) * 152 * SS
        hd.ellipse([x - 5 * SS, y - 5 * SS, x + 5 * SS, y + 5 * SS], fill=0)
    img.putalpha(ImageChops.multiply(img.getchannel("A"), hole))
    d = ImageDraw.Draw(img)
    d.ellipse([c - 135 * SS, c - 135 * SS, c + 135 * SS, c + 135 * SS], outline=(214, 178, 120, 255), width=2 * SS)
    finish(img, w, h, "charm/lace.png")


def charm_bow():
    """Ribbon bow for the top of the Charm theme."""
    w, h = 170, 96
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    S = SS
    white, line = (255, 252, 250, 255), (214, 178, 120, 255)
    cx, cy = w * S / 2, 40 * S
    for sgn in (-1, 1):
        loop = [(cx, cy), (cx + sgn * 70 * S, cy - 34 * S), (cx + sgn * 80 * S, cy), (cx + sgn * 70 * S, cy + 34 * S)]
        d.polygon(loop, fill=white, outline=line)
        tail = [(cx, cy + 6 * S), (cx + sgn * 40 * S, cy + 52 * S), (cx + sgn * 22 * S, cy + 46 * S), (cx + sgn * 16 * S, cy + 54 * S)]
        d.polygon(tail, fill=white, outline=line)
        d.line([(cx + sgn * 14 * S, cy), (cx + sgn * 60 * S, cy)], fill=line, width=S)
    d.rounded_rectangle([cx - 15 * S, cy - 17 * S, cx + 15 * S, cy + 17 * S], radius=8 * S, fill=white, outline=line, width=2 * S)
    finish(img, w, h, "charm/bow.png")


def handheld_grille():
    """Speaker grille for the Handheld theme."""
    w, h = 96, 60
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    for row in range(4):
        for col in range(7):
            x = (10 + col * 13 + (row % 2) * 6) * SS
            y = (9 + row * 14) * SS
            d.ellipse([x - 4 * SS, y - 4 * SS, x + 4 * SS, y + 4 * SS], fill=(0, 0, 0, 70))
    finish(img, w, h, "handheld/grille.png")


def nightlight_moon():
    """Dim crescent moon for the Nightlight theme."""
    w = h = 72
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    d.ellipse([8 * SS, 8 * SS, 64 * SS, 64 * SS], fill=(255, 214, 170, 150))
    cut = Image.new("L", img.size, 255)
    ImageDraw.Draw(cut).ellipse([24 * SS, 2 * SS, 76 * SS, 54 * SS], fill=0)
    img.putalpha(ImageChops.multiply(img.getchannel("A"), cut))
    finish(img, w, h, "nightlight/moon.png")


def _font(name, size):
    """A Windows system font, used only to rasterise fixed printed words into the pictures."""
    import os
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts", name), size * SS)


def _text_rot(img, xy, text, font, fill, angle):
    """Draw text rotated around its centre at xy (supersampled coordinates)."""
    box = font.getbbox(text)
    tw, th = box[2] - box[0], box[3] - box[1]
    tile = Image.new("RGBA", (tw + 8, th + 8), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((4 - box[0], 4 - box[1]), text, font=font, fill=fill)
    tile = tile.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(tile, (int(xy[0] - tile.size[0] / 2), int(xy[1] - tile.size[1] / 2)))


def festival_print():
    """Black print, crinkles, perforation and the plastic snap of a festival wristband.

    Drawn over a card in the accent colour, so the band itself changes with the colour preset.
    """
    w, h = 720, 170
    top, bot = 25, 145
    rnd = random.Random(12)
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    # crinkles of the paper-like band
    for _ in range(46):
        x = rnd.randrange(0, 600) * SS
        y = rnd.randrange(top, bot) * SS
        pts = [(x, y)]
        for _ in range(rnd.randrange(2, 5)):
            x += rnd.randrange(-30, 60) * SS
            y += rnd.randrange(-26, 26) * SS
            pts.append((x, min(max(y, top * SS), bot * SS)))
        d.line(pts, fill=(255, 255, 255, rnd.randrange(22, 60)) if rnd.random() < 0.6 else (0, 0, 0, rnd.randrange(12, 30)), width=SS)
    # left block
    d.rectangle([0, top * SS, 112 * SS, bot * SS], fill=(14, 14, 16, 255))
    d.text((14 * SS, (top + 6) * SS), "VR", font=_font("impact.ttf", 74), fill=(255, 255, 255, 255))
    d.text((15 * SS, (bot - 24) * SS), "ALL ACCESS", font=_font("bahnschrift.ttf", 15), fill=(255, 255, 255, 255))
    # micro print
    ink = (14, 14, 16, 235)
    d.text((128 * SS, (top + 6) * SS), "ADMIT ONE  \u00b7  VALID TONIGHT ONLY  \u00b7  NO RE-ENTRY  \u00b7  NON-TRANSFERABLE", font=_font("bahnschrift.ttf", 10), fill=ink)
    d.text((128 * SS, (bot - 19) * SS), "No. 0048127", font=_font("consolab.ttf", 13), fill=ink)
    x = 236 * SS
    while x < 372 * SS:
        bw = rnd.choice([1, 1, 2, 3]) * SS
        d.rectangle([x, (bot - 20) * SS, x + bw, (bot - 7) * SS], fill=ink)
        x += bw + rnd.choice([1, 2, 2, 3]) * SS
    d.text((384 * SS, (bot - 19) * SS), "KEEP ON WRIST", font=_font("bahnschrift.ttf", 12), fill=ink)
    # perforation and tear tab
    for y in range(top + 4, bot - 2, 8):
        d.ellipse([(518 - 2) * SS, y * SS, (518 + 2) * SS, (y + 4) * SS], fill=(0, 0, 0, 200))
    for k in range(1, 9):
        x0 = (524 + k * 14) * SS
        d.polygon([(x0, top * SS), (x0 + 7 * SS, top * SS), (x0 - 3 * SS, (top + 10) * SS), (x0 - 10 * SS, (top + 10) * SS)], fill=ink)
        d.polygon([(x0, (bot - 10) * SS), (x0 + 7 * SS, (bot - 10) * SS), (x0 - 3 * SS, bot * SS), (x0 - 10 * SS, bot * SS)], fill=ink)
    clip = Image.new("L", img.size, 0)
    ImageDraw.Draw(clip).rectangle([0, top * SS, 640 * SS, bot * SS], fill=255)
    img.putalpha(ImageChops.multiply(img.getchannel("A"), clip))
    _text_rot(img, (556 * SS, 85 * SS), "SETTINGS", _font("impact.ttf", 24), ink, 90)
    # plastic snap
    cx, cy, r = 652 * SS, 85 * SS, 58 * SS
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - r + 3 * SS, cy - r + 6 * SS, cx + r + 3 * SS, cy + r + 6 * SS], fill=(0, 0, 0, 110))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4 * SS)))
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(246, 246, 242, 255), outline=(150, 150, 146, 255), width=SS)
    d.ellipse([cx - r + 7 * SS, cy - r + 7 * SS, cx + r - 7 * SS, cy + r - 7 * SS], outline=(196, 196, 190, 255), width=2 * SS)
    d.arc([cx - r + 3 * SS, cy - r + 3 * SS, cx + r - 3 * SS, cy + r - 3 * SS], 200, 290, fill=(255, 255, 255, 255), width=3 * SS)
    f = _font("impact.ttf", 30)
    box = f.getbbox("APPS")
    d.text((cx - (box[2] + box[0]) / 2, cy - (box[3] + box[1]) / 2), "APPS", font=f, fill=(30, 30, 34, 255))
    finish(img, w, h, "festival/print.png")


def _gloss(w, h, radius, path, label=None, hole=True):
    """Shading and highlight for a bead of any colour (laid over a card in that colour)."""
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    W, H, R = w * SS, h * SS, radius * SS
    shade = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.rounded_rectangle([0, 0, W - 1, H - 1], radius=R, fill=(0, 0, 0, 80))
    sd.rounded_rectangle([-W * 0.08, -H * 0.16, W * 0.9, H * 0.86], radius=R, fill=(0, 0, 0, 0))
    shade = shade.filter(ImageFilter.GaussianBlur(max(2, w // 10) * SS))
    img.alpha_composite(shade)
    hi = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(hi).ellipse([W * 0.16, H * 0.10, W * 0.56, H * 0.34], fill=(255, 255, 255, 190))
    img.alpha_composite(hi.filter(ImageFilter.GaussianBlur(max(1, w // 22) * SS)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=R, outline=(0, 0, 0, 60), width=SS)
    if label:
        f = _font("ariblk.ttf", int(h * 0.2))
        box = f.getbbox(label)
        d.text((W / 2 - (box[2] + box[0]) / 2 + SS, H / 2 - (box[3] + box[1]) / 2 + SS), label, font=f, fill=(0, 0, 0, 70))
        d.text((W / 2 - (box[2] + box[0]) / 2, H / 2 - (box[3] + box[1]) / 2), label, font=f, fill=(255, 255, 255, 255))
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, H - 1], radius=R, fill=255)
    img.putalpha(ImageChops.multiply(img.getchannel("A"), mask))
    finish(img, w, h, path)


def beads_art():
    """Gloss overlays for the Beads theme: small beads, letter tiles and the two big charm beads."""
    _gloss(46, 46, 23, "beads/bead.png")
    _gloss(62, 92, 14, "beads/tile.png")
    _gloss(104, 104, 52, "beads/charm-apps.png", "APPS")
    _gloss(104, 104, 52, "beads/charm-set.png", "SET")


def flip_strap():
    """Grain, edge shading, stitches, holes and the engraved brass plates of a leather strap.

    Drawn over a card in the accent colour, so the leather changes with the colour preset.
    """
    w, h = 720, 120
    rnd = random.Random(9)
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    for _ in range(2600):
        x, y = rnd.randrange(w * SS), rnd.randrange(h * SS)
        r = rnd.randrange(1, 3) * SS
        d.ellipse([x - r, y - r, x + r, y + r], fill=(0, 0, 0, rnd.randrange(8, 26)) if rnd.random() < 0.6 else (255, 255, 255, rnd.randrange(6, 18)))
    img = img.filter(ImageFilter.GaussianBlur(SS * 0.6))
    edge = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ed = ImageDraw.Draw(edge)
    ed.rectangle([0, 0, w * SS, h * SS], fill=(0, 0, 0, 120))
    ed.rounded_rectangle([5 * SS, 5 * SS, (w - 5) * SS, (h - 5) * SS], radius=8 * SS, fill=(0, 0, 0, 0))
    img.alpha_composite(edge.filter(ImageFilter.GaussianBlur(5 * SS)))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 2 * SS, w * SS, 4 * SS], fill=(255, 255, 255, 40))
    for y in (13, h - 13):
        for x in range(16, w - 14, 15):
            d.line([x * SS, y * SS, (x + 9) * SS, (y - 1) * SS], fill=(244, 232, 204, 255), width=2 * SS)
            d.line([x * SS, (y + 2) * SS, (x + 9) * SS, (y + 1) * SS], fill=(0, 0, 0, 70), width=SS)
    for x in (664, 692):
        d.ellipse([(x - 7) * SS, 53 * SS, (x + 7) * SS, 67 * SS], fill=(10, 8, 6, 235))
        d.arc([(x - 7) * SS, 53 * SS, (x + 7) * SS, 67 * SS], 20, 160, fill=(255, 255, 255, 70), width=SS)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=10 * SS, fill=255)
    img.putalpha(ImageChops.multiply(img.getchannel("A"), mask))
    d = ImageDraw.Draw(img)
    for x0, label in ((34, "APPS"), (522, "SET")):
        x1, y0, y1 = x0 + 124, 30, 90
        d.rounded_rectangle([(x0 + 2) * SS, (y0 + 4) * SS, (x1 + 2) * SS, (y1 + 4) * SS], radius=8 * SS, fill=(0, 0, 0, 90))
        plate = vgradient((x1 - x0) * SS, (y1 - y0) * SS, [(0, (250, 232, 170)), (0.45, (206, 168, 88)), (1, (150, 112, 48))]).convert("RGBA")
        pm = Image.new("L", plate.size, 0)
        ImageDraw.Draw(pm).rounded_rectangle([0, 0, plate.size[0] - 1, plate.size[1] - 1], radius=8 * SS, fill=255)
        img.paste(plate, (x0 * SS, y0 * SS), pm)
        d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], radius=8 * SS, outline=(96, 68, 24, 255), width=SS)
        for rx in (x0 + 12, x1 - 12):
            d.ellipse([(rx - 5) * SS, 55 * SS, (rx + 5) * SS, 65 * SS], fill=(236, 210, 140, 255), outline=(96, 68, 24, 255), width=SS)
        f = _font("georgiab.ttf", 22)
        box = f.getbbox(label)
        cx, cy = (x0 + x1) / 2 * SS, (y0 + y1) / 2 * SS
        d.text((cx - (box[2] + box[0]) / 2, cy - (box[3] + box[1]) / 2 + SS), label, font=f, fill=(255, 246, 210, 200))
        d.text((cx - (box[2] + box[0]) / 2, cy - (box[3] + box[1]) / 2), label, font=f, fill=(74, 50, 14, 255))
    finish(img, w, h, "flip/strap.png")


def flip_case():
    """Brass case with two flip cards; the time is drawn over it by the theme."""
    w, h = 330, 200
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([6 * SS, 10 * SS, (w - 2) * SS, (h - 1) * SS], radius=26 * SS, fill=(0, 0, 0, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5 * SS)))
    brass = vgradient(w * SS, h * SS, [(0, (255, 240, 184)), (0.2, (214, 176, 96)), (0.6, (188, 148, 70)), (1, (126, 92, 36))]).convert("RGBA")
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([2 * SS, 2 * SS, (w - 6) * SS, (h - 8) * SS], radius=26 * SS, fill=255)
    img.paste(brass, (0, 0), m)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([2 * SS, 2 * SS, (w - 6) * SS, (h - 8) * SS], radius=26 * SS, outline=(90, 64, 20, 255), width=SS)
    d.rounded_rectangle([14 * SS, 14 * SS, (w - 18) * SS, (h - 20) * SS], radius=16 * SS, fill=(8, 8, 9, 255), outline=(90, 64, 20, 255), width=2 * SS)
    for x0 in (29, 170):
        d.rounded_rectangle([x0 * SS, 26 * SS, (x0 + 126) * SS, 138 * SS], radius=9 * SS, fill=(34, 34, 38, 255))
        d.rounded_rectangle([x0 * SS, 26 * SS, (x0 + 126) * SS, 82 * SS], radius=9 * SS, fill=(44, 44, 49, 255))
        d.rectangle([x0 * SS, 70 * SS, (x0 + 126) * SS, 82 * SS], fill=(44, 44, 49, 255))
        for hx in (x0 - 4, x0 + 126):
            d.rectangle([hx * SS, 76 * SS, (hx + 4) * SS, 88 * SS], fill=(120, 120, 126, 255))
    d.line([24 * SS, 144 * SS, 302 * SS, 144 * SS], fill=(60, 60, 64, 255), width=SS)
    finish(img, w, h, "flip/case.png")


if __name__ == "__main__":
    instant_photo()
    instant_photos()
    tape_strip("tape/tape-a.png", 220, 90, 8, (222, 204, 150, 215), 3)
    tape_strip("tape/tape-b.png", 200, 90, -11, (222, 204, 150, 215), 5)
    tape_burst()
    booth_backdrop()
    booth_record()
    ticket_body()
    ticket_receipt_edge()
    charm_lace()
    charm_bow()
    handheld_grille()
    nightlight_moon()
    festival_print()
    beads_art()
    flip_strap()
    flip_case()
