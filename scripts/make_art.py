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


if __name__ == "__main__":
    instant_photo()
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
