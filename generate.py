#!/usr/bin/env python3
"""Render the 29 Nov 2026 world-news front page (1024x1024) from stories.json.

Layout: masthead, lead story with a drawn ballot-box illustration, a
numbered world map, a markets strip, a 3x4 grid of story cards, and a
ticker of six more items. Everything is drawn with Pillow primitives;
no external images, no network. Deterministic: same input, same bytes.
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (20, 20, 20)
RED = (179, 38, 30)
NAVY = (29, 42, 74)
BLUE = (29, 78, 137)
GREY = (96, 94, 88)
CARD = (255, 255, 255)
SEA = (198, 220, 232)
LAND = (232, 222, 196)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


# Coarse continent outlines as (lon, lat) rings, drawn on an
# equirectangular projection.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-75, 73), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35),
     (-80, 26), (-85, 30), (-90, 21), (-97, 16), (-105, 20), (-115, 28),
     (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-80, -5), (-80, -15), (-70, -20), (-65, -30),
     (-60, -35), (-55, -40), (-60, -45), (-65, -52), (-70, -55), (-72, -40),
     (-73, -25), (-77, -12), (-80, 0)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (25, 65), (20, 70),
     (15, 70), (5, 62), (5, 58), (-5, 50), (-10, 44)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (48, 11), (51, 10), (45, 0), (40, -10), (35, -20), (30, -28),
     (25, -33), (18, -35), (12, -18), (13, -5), (9, 4), (-8, 5), (-15, 11)],
    [(30, 62), (40, 68), (55, 70), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 67), (178, 65), (162, 60), (158, 52), (142, 50),
     (140, 40), (135, 35), (130, 33), (122, 30), (120, 25), (110, 20),
     (105, 10), (100, 8), (95, 15), (90, 22), (85, 20), (80, 10), (75, 8),
     (70, 22), (65, 25), (60, 25), (55, 26), (50, 28), (45, 30), (40, 36),
     (35, 36), (30, 40)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (130, -32), (135, -35),
     (140, -38), (145, -38), (150, -37), (153, -27), (150, -22), (146, -19),
     (142, -15), (142, -11), (137, -12), (135, -15), (130, -13), (126, -14),
     (122, -17), (118, -20)],
]

# Display nudges (dx, dy in px) so close pins do not sit on each other.
NUDGE = {2: (16, -4), 3: (-16, -14), 4: (12, -8), 5: (-16, -12),
         6: (16, -10), 7: (-18, 8), 10: (12, 16), 11: (0, -16)}


def draw_map(draw, box, stories):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=SEA, outline=INK, width=2)
    def proj(lon, lat):
        px = x0 + (lon + 170.0) / 360.0 * (x1 - x0)
        py = y0 + (84.0 - lat) / 142.0 * (y1 - y0)
        return (px, py)
    for ring in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in ring]
        draw.polygon(pts, fill=LAND, outline=(120, 110, 80))
    for s in stories:
        px, py = proj(s["lon"], s["lat"])
        dx, dy = NUDGE.get(s["n"], (0, 0))
        cx, cy = px + dx, py + dy
        if (dx, dy) != (0, 0):
            draw.line([(px, py), (cx, cy)], fill=INK, width=1)
            draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=INK)
        r = 7
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
                     outline=(255, 255, 255), width=2)
        label = str(s["n"])
        tw = draw.textlength(label, font=SANS_B(10))
        draw.text((cx - tw / 2, cy - 7), label, font=SANS_B(10),
                  fill=(255, 255, 255))


def draw_ballot(draw, box):
    """Ballot box with a checked ballot and a 62% YES badge."""
    import math
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(233, 228, 214), outline=INK, width=2)
    cx = (x0 + x1) // 2
    # sun rays behind the paper, upper half only
    for i in range(9):
        ang = math.pi * (0.12 + 0.095 * i)
        rx = cx + 120 * math.cos(ang)
        ry = (y0 + 62) - 52 * math.sin(ang)
        draw.line([(cx, y0 + 62), (rx, ry)], fill=(214, 178, 74), width=3)
    # ballot paper sliding into the slot
    draw.polygon([(cx - 36, y0 + 6), (cx + 28, y0 + 6), (cx + 18, y0 + 50),
                  (cx - 46, y0 + 50)], fill=(255, 255, 255), outline=INK)
    draw.line([(cx - 28, y0 + 20), (cx + 12, y0 + 20)], fill=GREY, width=2)
    draw.line([(cx - 27, y0 + 30), (cx + 13, y0 + 30)], fill=GREY, width=2)
    draw.line([(cx - 26, y0 + 40), (cx + 14, y0 + 40)], fill=GREY, width=2)
    # check mark on the ballot
    draw.line([(cx - 20, y0 + 44), (cx - 12, y0 + 50), (cx + 2, y0 + 34)],
              fill=RED, width=4)
    # box
    draw.rectangle([cx - 80, y0 + 52, cx + 80, y1 - 8], fill=NAVY,
                   outline=INK, width=2)
    draw.rectangle([cx - 80, y0 + 52, cx + 80, y0 + 64], fill=RED)
    draw.rectangle([cx - 24, y0 + 56, cx + 24, y0 + 61], fill=(20, 20, 20))
    label = "VOTE  •  TAIWAN"
    tw = draw.textlength(label, font=SANS_B(13))
    draw.text((cx - tw / 2, y0 + 72), label, font=SANS_B(13),
              fill=(255, 255, 255))
    # 62% YES badge
    bx, by, br = x1 - 62, y0 + 50, 38
    draw.ellipse([bx - br, by - br, bx + br, by + br], fill=RED,
                 outline=(255, 255, 255), width=3)
    draw.text((bx - 23, by - 21), "62%", font=SANS_B(21), fill=(255, 255, 255))
    draw.text((bx - 15, by + 2), "YES", font=SANS_B(13), fill=(255, 255, 255))


def main():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as f:
        data = json.load(f)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([8, 8, W - 9, H - 9], outline=INK, width=3)

    # ---- masthead ----
    d.text((24, 20), "MAKE.FUN  •  DAILY NEWS IMAGE", font=SANS_B(13), fill=RED)
    d.text((24, 44), "THE WORLD TODAY", font=SERIF_B(52), fill=INK)
    right = "SUNDAY, 29 NOVEMBER 2026"
    d.text((W - 24 - d.textlength(right, font=SANS_B(15)), 24), right,
           font=SANS_B(15), fill=INK)
    sub = "No. 29  •  $100 PRIZE  •  TOP 50 PAID"
    d.text((W - 24 - d.textlength(sub, font=SANS(13)), 46), sub,
           font=SANS(13), fill=GREY)
    d.line([(24, 104), (W - 24, 104)], fill=INK, width=3)
    d.line([(24, 108), (W - 24, 108)], fill=INK, width=1)

    # ---- lead story (left) ----
    lead = data["lead"]
    lx, lw = 24, 600
    y = 122
    d.text((lx, y), lead["kicker"], font=SANS_B(15), fill=RED)
    y += 24
    y = text_block(d, lx, y,
                   wrap(d, lead["headline"], SERIF_B(31), lw),
                   SERIF_B(31), INK, 36)
    y += 6
    y = text_block(d, lx, y,
                   wrap(d, lead["deck"], SANS(15), lw),
                   SANS(15), (52, 52, 52), 20)
    draw_ballot(d, (lx, 268, lx + lw, 368))

    # ---- world map (right) ----
    mx0, mx1 = 640, 1000
    d.text((mx0, 122), "THE WORLD IN 12 PLACES", font=SANS_B(15), fill=INK)
    d.text((mx0, 142), "Numbers match the stories below.",
           font=SANS(12), fill=GREY)
    draw_map(d, (mx0, 164, mx1, 368), data["stories"])

    # ---- markets strip ----
    d.rectangle([24, 382, 1000, 424], fill=NAVY)
    mk = data["markets"]
    d.text((36, 388), mk["label"], font=SANS_B(12), fill=(255, 214, 90))
    items = "   •   ".join(mk["items"])
    d.text((36, 406), items, font=SANS(12), fill=(255, 255, 255))

    # ---- story grid 3 x 4 ----
    gx, gy = 24, 438
    cw, ch, gap = 312, 118, 12
    for i, s in enumerate(data["stories"]):
        col, row = i % 3, i // 3
        x = gx + col * (cw + gap)
        yy = gy + row * (ch + gap)
        d.rectangle([x, yy, x + cw, yy + ch], fill=CARD, outline=(180, 176, 166),
                    width=1)
        d.ellipse([x + 10, yy + 10, x + 32, yy + 32], fill=RED)
        num = str(s["n"])
        tw = d.textlength(num, font=SANS_B(13))
        d.text((x + 21 - tw / 2, yy + 14), num, font=SANS_B(13),
               fill=(255, 255, 255))
        d.text((x + 40, yy + 11), s["place"], font=SANS_B(12), fill=RED)
        hy = text_block(d, x + 10, yy + 38,
                        wrap(d, s["headline"], SANS_B(14), cw - 20),
                        SANS_B(14), INK, 17)
        text_block(d, x + 10, hy + 2,
                   wrap(d, s["detail"], SANS(11.5), cw - 20),
                   SANS(11.5), (72, 70, 66), 14)

    # ---- ticker ----
    ty = 948
    d.rectangle([24, ty, 1000, 1000], fill=RED)
    tick = "ALSO:  " + "   •   ".join(data["ticker"])
    lines = wrap(d, tick, SANS_B(12.5), 1000 - 48)
    text_block(d, 36, ty + 8, lines, SANS_B(12.5), (255, 255, 255), 16)

    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
