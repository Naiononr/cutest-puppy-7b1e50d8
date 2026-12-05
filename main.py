#!/usr/bin/env python3
"""Draw the Cutest Puppy — a fully procedural cartoon puppy, drawn with
code (PIL shapes only, no photos or copied artwork) for make.fun's
"Draw the Cutest Puppy" bounty.

Writes one image to /output/entry.png (override with ENTRY_OUTPUT).
No network, no extra files, stdlib + Pillow only.
"""
import os
import math
from PIL import Image, ImageDraw, ImageFilter

SS = 2                      # supersample factor for smooth edges
W = H = 1024
OUT = os.environ.get("ENTRY_OUTPUT", "/output/entry.png")

# --- palette -------------------------------------------------------------
CREAM_BG_TOP = (255, 227, 194)
CREAM_BG_BOT = (255, 247, 234)
SUN = (255, 214, 120)
GRASS = (168, 216, 160)
GRASS_DARK = (140, 200, 138)
FUR = (233, 169, 75)        # golden caramel
FUR_DARK = (206, 138, 52)
FUR_LIGHT = (255, 243, 223)  # muzzle / chest cream
EAR = (122, 74, 33)         # floppy ears, dark chocolate
EAR_INNER = (242, 160, 160)
OUTLINE = (90, 58, 41)      # soft dark brown outline
EYE = (43, 27, 18)
NOSE = (91, 58, 41)
TONGUE = (244, 130, 150)
BLUSH = (246, 168, 168)
BANDANA = (228, 87, 46)
BANDANA_DARK = (198, 62, 32)
BOW = (244, 130, 170)
HEART = (244, 130, 150)
WHITE = (255, 255, 255)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def heart(draw, cx, cy, s, fill):
    """A small heart centred at (cx, cy), size s."""
    pts = []
    for deg in range(0, 361, 4):
        t = math.radians(deg)
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * s / 16.0, cy - y * s / 16.0))
    draw.polygon(pts, fill=fill)


def star(draw, cx, cy, r, fill):
    pts = []
    for i in range(10):
        ang = math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy - rr * math.sin(ang)))
    draw.polygon(pts, fill=fill)


def main():
    S = SS
    w = h = W * S
    img = Image.new("RGB", (w, h), CREAM_BG_BOT)
    d = ImageDraw.Draw(img, "RGBA")

    # --- background: warm vertical gradient ------------------------------
    for y in range(h):
        d.line([(0, y), (w, y)], fill=lerp(CREAM_BG_TOP, CREAM_BG_BOT, y / h))

    # soft sun, top-left, with gentle glow
    sun_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sun_layer)
    sd.ellipse([w * 0.03, h * 0.02, w * 0.20, h * 0.19], fill=SUN + (70,))
    sd.ellipse([w * 0.06, h * 0.05, w * 0.17, h * 0.16], fill=SUN + (255,))
    for k in range(12):
        a = k * math.pi / 6
        x0 = w * 0.115 + math.cos(a) * w * 0.105
        y0 = h * 0.105 + math.sin(a) * h * 0.105
        x1 = w * 0.115 + math.cos(a) * w * 0.135
        y1 = h * 0.105 + math.sin(a) * h * 0.135
        sd.line([(x0, y0), (x1, y1)], fill=SUN + (200,), width=6 * S)
    img.paste(Image.alpha_composite(img.convert("RGBA"), sun_layer).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # faint polka dots
    for (fx, fy, fr, fa) in [(0.86, 0.12, 0.018, 26), (0.80, 0.30, 0.012, 22),
                             (0.12, 0.42, 0.014, 20), (0.90, 0.55, 0.016, 24),
                             (0.06, 0.72, 0.012, 20), (0.94, 0.78, 0.013, 18)]:
        d.ellipse([w * fx - w * fr, h * fy - h * fr, w * fx + w * fr, h * fy + h * fr],
                  fill=(255, 255, 255, fa))

    # floating hearts (right side + one left)
    for (fx, fy, fs) in [(0.88, 0.22, 46), (0.82, 0.42, 30), (0.10, 0.20, 34),
                         (0.16, 0.58, 26), (0.90, 0.68, 30)]:
        heart(d, w * fx, h * fy, fs * S, HEART + (235,))

    # --- grass hill -------------------------------------------------------
    d.ellipse([-w * 0.15, h * 0.86, w * 1.15, h * 1.25], fill=GRASS)
    d.ellipse([-w * 0.15, h * 0.885, w * 1.15, h * 1.25], fill=GRASS_DARK)
    # little grass tufts (small blades)
    for (fx, fy) in [(0.10, 0.885), (0.24, 0.905), (0.78, 0.895), (0.92, 0.915)]:
        x, y = w * fx, h * fy
        for dx, lean in [(-16, -8), (0, 0), (16, 8)]:
            d.polygon([(x + (dx - 5) * S, y), (x + (dx + lean) * S, y - 30 * S),
                       (x + (dx + 5) * S, y)], fill=GRASS_DARK)

    # --- tail: smooth curl made of overlapping circles along a bezier ----
    def bez(p0, p1, p2, t):
        return ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])

    tp0, tp1, tp2 = (w * 0.70, h * 0.84), (w * 0.82, h * 0.80), (w * 0.85, h * 0.63)
    for i in range(40):
        t = i / 39.0
        x, y = bez(tp0, tp1, tp2, t)
        r = (30 - 8 * t) * S
        d.ellipse([x - r, y - r, x + r, y + r], fill=OUTLINE)
    for i in range(40):
        t = i / 39.0
        x, y = bez(tp0, tp1, tp2, t)
        r = (23 - 7 * t) * S
        d.ellipse([x - r, y - r, x + r, y + r], fill=FUR)
    tipx, tipy = bez(tp0, tp1, tp2, 1.0)
    d.ellipse([tipx - 12 * S, tipy - 12 * S, tipx + 12 * S, tipy + 12 * S], fill=FUR_LIGHT)

    # --- body (sitting, chest forward) ------------------------------------
    d.ellipse([w * 0.26, h * 0.66, w * 0.74, h * 0.97], fill=OUTLINE)
    d.ellipse([w * 0.265, h * 0.665, w * 0.735, h * 0.965], fill=FUR)
    # cream belly / chest patch
    d.ellipse([w * 0.40, h * 0.70, w * 0.60, h * 0.95], fill=FUR_LIGHT)

    # --- floppy ears (behind head) ----------------------------------------
    def ear(side):
        # side: -1 left, +1 right. Drawn as a rotated rounded shape.
        layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ed = ImageDraw.Draw(layer)
        cx = w * (0.5 + side * 0.27)
        # long droopy ear: big rounded blob
        ed.ellipse([cx - 95 * S, h * 0.24, cx + 95 * S, h * 0.62], fill=OUTLINE)
        ed.ellipse([cx - 88 * S, h * 0.245, cx + 88 * S, h * 0.615], fill=EAR)
        ed.ellipse([cx - 52 * S, h * 0.30, cx + 52 * S, h * 0.55], fill=EAR_INNER)
        ed.ellipse([cx - 40 * S, h * 0.31, cx + 40 * S, h * 0.53], fill=EAR)
        layer = layer.rotate(-side * 14, center=(cx, h * 0.30), resample=Image.BICUBIC)
        return layer

    for side in (-1, 1):
        img.paste(Image.alpha_composite(img.convert("RGBA"), ear(side)).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # --- head -------------------------------------------------------------
    d.ellipse([w * 0.20, h * 0.17, w * 0.80, h * 0.63], fill=OUTLINE)
    d.ellipse([w * 0.205, h * 0.175, w * 0.795, h * 0.625], fill=FUR)
    # darker patch over left eye (like a spotty pup) — soft, no hard ring
    d.ellipse([w * 0.295, h * 0.195, w * 0.475, h * 0.395], fill=(222, 158, 66))
    # forehead tuft: one small curved sprout
    d.arc([w * 0.475, h * 0.145, w * 0.525, h * 0.205], start=200, end=340,
          fill=OUTLINE, width=8 * S)
    d.arc([w * 0.478, h * 0.148, w * 0.522, h * 0.202], start=200, end=340,
          fill=FUR_DARK, width=4 * S)

    # --- muzzle (cream patch) ---------------------------------------------
    d.ellipse([w * 0.355, h * 0.44, w * 0.645, h * 0.625], fill=FUR_LIGHT)
    d.ellipse([w * 0.355, h * 0.44, w * 0.645, h * 0.625], outline=OUTLINE, width=4 * S)

    # --- eyes: huge, glossy, sparkling ------------------------------------
    def eye(cx, cy, r):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=OUTLINE)
        d.ellipse([cx - r + 5 * S, cy - r + 5 * S, cx + r - 5 * S, cy + r - 5 * S], fill=EYE)
        # big sparkle
        d.ellipse([cx - r * 0.55, cy - r * 0.62, cx - r * 0.05, cy - r * 0.12], fill=WHITE)
        # small sparkle
        d.ellipse([cx + r * 0.28, cy + r * 0.30, cx + r * 0.58, cy + r * 0.60], fill=WHITE)
        # tiny reflected dot
        d.ellipse([cx - r * 0.15, cy + r * 0.45, cx + r * 0.05, cy + r * 0.65], fill=(255, 255, 255, 200))

    eye(w * 0.385, h * 0.375, 62 * S)
    eye(w * 0.615, h * 0.375, 62 * S)
    # happy raised eyebrow arcs
    for cx in (w * 0.385, w * 0.615):
        d.arc([cx - 52 * S, h * 0.27, cx + 52 * S, h * 0.345], start=200, end=340,
              fill=OUTLINE, width=8 * S)

    # --- blush cheeks -------------------------------------------------------
    for cx in (w * 0.30, w * 0.70):
        d.ellipse([cx - 42 * S, h * 0.485, cx + 42 * S, h * 0.545], fill=BLUSH + (220,))

    # --- nose: soft heart-shaped ------------------------------------------
    heart(d, w * 0.5, h * 0.475, 62 * S, NOSE)
    d.ellipse([w * 0.475, h * 0.44, w * 0.505, h * 0.465], fill=(255, 255, 255, 220))

    # --- mouth + tongue -----------------------------------------------------
    d.arc([w * 0.44, h * 0.50, w * 0.50, h * 0.575], start=10, end=170, fill=OUTLINE, width=7 * S)
    d.arc([w * 0.50, h * 0.50, w * 0.56, h * 0.575], start=10, end=170, fill=OUTLINE, width=7 * S)
    # little tongue peeking out, lopsided for charm
    d.rounded_rectangle([w * 0.485, h * 0.545, w * 0.545, h * 0.625], radius=28 * S,
                        fill=OUTLINE)
    d.rounded_rectangle([w * 0.49, h * 0.545, w * 0.54, h * 0.62], radius=24 * S, fill=TONGUE)
    d.line([(w * 0.515, h * 0.565), (w * 0.515, h * 0.61)], fill=(200, 90, 110), width=4 * S)

    # --- whisker dots -------------------------------------------------------
    for (fx, fy) in [(0.40, 0.50), (0.415, 0.535), (0.60, 0.50), (0.585, 0.535)]:
        d.ellipse([w * fx - 4 * S, h * fy - 4 * S, w * fx + 4 * S, h * fy + 4 * S],
                  fill=(150, 105, 70))

    # --- pink bow on the right ear ------------------------------------------
    bx, by = w * 0.735, h * 0.235
    d.polygon([(bx, by), (bx - 52 * S, by - 34 * S), (bx - 52 * S, by + 34 * S)], fill=BOW)
    d.polygon([(bx, by), (bx + 52 * S, by - 34 * S), (bx + 52 * S, by + 34 * S)], fill=BOW)
    d.ellipse([bx - 16 * S, by - 16 * S, bx + 16 * S, by + 16 * S], fill=(214, 90, 130))

    # --- red bandana around the neck ----------------------------------------
    d.polygon([(w * 0.33, h * 0.615), (w * 0.67, h * 0.615), (w * 0.50, h * 0.76)],
              fill=BANDANA_DARK)
    d.polygon([(w * 0.345, h * 0.615), (w * 0.655, h * 0.615), (w * 0.50, h * 0.74)],
              fill=BANDANA)
    # bandana knot
    d.ellipse([w * 0.475, h * 0.60, w * 0.525, h * 0.645], fill=BANDANA_DARK)
    # white polka dots on the bandana
    for (fx, fy) in [(0.44, 0.645), (0.56, 0.645), (0.50, 0.685), (0.465, 0.70), (0.535, 0.70)]:
        d.ellipse([w * fx - 9 * S, h * fy - 9 * S, w * fx + 9 * S, h * fy + 9 * S], fill=WHITE)

    # --- front paws ---------------------------------------------------------
    for cx in (w * 0.40, w * 0.60):
        d.ellipse([cx - 78 * S, h * 0.845, cx + 78 * S, h * 0.955], fill=OUTLINE)
        d.ellipse([cx - 72 * S, h * 0.85, cx + 72 * S, h * 0.95], fill=FUR_LIGHT)
        # toe lines
        for dx in (-26, 0, 26):
            d.line([(cx + dx * S, h * 0.885), (cx + dx * S, h * 0.945)],
                   fill=(190, 150, 110), width=5 * S)
        # tiny toe beans
        for dx in (-26, 0, 26):
            d.ellipse([cx + (dx - 8) * S, h * 0.925, cx + (dx + 8) * S, h * 0.945],
                      fill=(244, 180, 180))

    # --- downscale, save ----------------------------------------------------
    img = img.resize((W, H), Image.LANCZOS)
    os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT}: {W}x{H}, {os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    main()
