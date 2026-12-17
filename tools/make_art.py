#!/usr/bin/env python3
"""Fulcrum Fuel art: original, drawn in code with PIL. No AI images,
no copied assets, no text in art except title.png.

A remote Ethiopian-highland fuel station at dawn: stained-glass sky
bands, flat-topped mesas, a deep gorge with a river, a station hut on
the left cliff and village huts on the right. Warm palette throughout.

Outputs art/*.png + art/atlas.atlas.
Run: python3 tools/make_art.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(os.path.dirname(HERE), "art")
os.makedirs(ART, exist_ok=True)
random.seed(30)

SS = 2  # supersample factor; everything is drawn big, then shrunk

# ---- palette -------------------------------------------------------------
INK = (59, 35, 20, 255)        # warm dark-brown outline
CREAM = (255, 240, 214, 255)
SAND = (238, 199, 141, 255)
ORANGE = (232, 116, 42, 255)
EMBER = (198, 74, 36, 255)
TERRA = (176, 92, 58, 255)
GOLD = (245, 176, 65, 255)
TEAL = (46, 125, 120, 255)
TEAL_D = (32, 92, 90, 255)
WOOD = (146, 94, 52, 255)
WOOD_D = (108, 66, 36, 255)
STONE = (150, 132, 116, 255)
STONE_D = (112, 96, 82, 255)
IRON = (96, 104, 116, 255)
IRON_D = (64, 72, 84, 255)
RED = (190, 52, 42, 255)
GREEN = (92, 160, 74, 255)
SKIN = (122, 74, 46, 255)
SKIN_L = (150, 96, 60, 255)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


# ---- scaled drawing helpers ----------------------------------------------
def canvas(w, h, opaque=False):
    bg = (0, 0, 0, 255) if opaque else (0, 0, 0, 0)
    img = Image.new("RGBA", (w * SS, h * SS), bg)
    return img, ImageDraw.Draw(img)


def save(img, name):
    w, h = img.size[0] // SS, img.size[1] // SS
    img = img.resize((w, h), Image.LANCZOS)
    img.save(os.path.join(ART, name))
    print(name, img.size, os.path.getsize(os.path.join(ART, name)), "bytes")


def _b(box):
    return [v * SS for v in box]


def _p(pts):
    return [(x * SS, y * SS) for x, y in pts]


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(_b(box), radius=r * SS, fill=fill,
                        outline=outline, width=max(1, int(width * SS)))


def rect(d, box, fill=None, outline=None, width=1):
    d.rectangle(_b(box), fill=fill, outline=outline,
                width=max(1, int(width * SS)))


def ell(d, box, fill=None, outline=None, width=1):
    d.ellipse(_b(box), fill=fill, outline=outline,
              width=max(1, int(width * SS)))


def poly(d, pts, fill=None, outline=None, width=1):
    d.polygon(_p(pts), fill=fill)
    if outline:
        d.line(_p(pts + [pts[0]]), fill=outline, width=max(1, int(width * SS)),
               joint="curve")


def line(d, pts, fill, width=1):
    d.line(_p(pts), fill=fill, width=max(1, int(width * SS)), joint="curve")


def arc(d, box, start, end, fill, width=1):
    d.arc(_b(box), start, end, fill=fill, width=max(1, int(width * SS)))


def rivet(d, cx, cy, r=4, fill=GOLD):
    ell(d, [cx - r, cy - r, cx + r, cy + r], fill=fill, outline=INK, width=1.5)
    ell(d, [cx - r * 0.35, cy - r * 0.45, cx + r * 0.15, cy - r * 0.05],
        fill=(255, 255, 255, 190))


def shadow(d, cx, cy, rx, ry=10):
    ell(d, [cx - rx, cy - ry, cx + rx, cy + ry], fill=(59, 35, 20, 70))


# ---- background ------------------------------------------------------------
def hut(d, x, y, s, wall, roof):
    """Small hut, base-centre at (x, y), scale s (~1 = 90px wide)."""
    w, h = 46 * s, 34 * s
    rect(d, [x - w / 2, y - h, x + w / 2, y], fill=wall, outline=INK, width=2)
    poly(d, [(x - w / 2 - 8 * s, y - h), (x, y - h - 24 * s),
             (x + w / 2 + 8 * s, y - h)], fill=roof, outline=INK, width=2)
    rect(d, [x - 7 * s, y - 22 * s, x + 7 * s, y], fill=WOOD_D, outline=INK, width=1.5)
    rect(d, [x + 12 * s, y - 26 * s, x + 20 * s, y - 17 * s],
         fill=GOLD, outline=INK, width=1.5)


def acacia(d, x, y, s):
    line(d, [(x, y), (x + 3 * s, y - 34 * s)], INK, 4 * s)
    line(d, [(x + 3 * s, y - 30 * s), (x - 20 * s, y - 44 * s)], INK, 3 * s)
    line(d, [(x + 3 * s, y - 32 * s), (x + 24 * s, y - 46 * s)], INK, 3 * s)
    for cx, cy, rx in [(x - 22 * s, y - 48 * s, 26 * s),
                       (x + 4 * s, y - 54 * s, 30 * s),
                       (x + 27 * s, y - 49 * s, 24 * s)]:
        ell(d, [cx - rx, cy - 8 * s, cx + rx, cy + 8 * s],
            fill=(74, 104, 58, 255), outline=INK, width=1.5)


def background():
    W, H = 1136, 640
    img, d = canvas(W, H, opaque=True)
    # stained-glass sky: wavy horizontal bands, dawn gradient top->horizon
    bands = [(38, 62, 99), (52, 92, 122), (86, 124, 138), (150, 138, 122),
             (205, 140, 98), (232, 150, 84), (245, 176, 96), (250, 200, 120),
             (252, 216, 150)]
    horizon = 440
    rect(d, [0, 0, W, horizon], fill=bands[0] + (255,))
    bh = horizon / len(bands)
    for i, col in enumerate(bands):
        y0 = i * bh
        pts = []
        for x in range(0, W + 40, 40):
            pts.append((x, y0 + 7 * math.sin(x / 170.0 + i * 1.7)))
        pts += [(W, y0 + bh + 14), (0, y0 + bh + 14)]
        poly(d, pts, fill=col + (255,))
        line(d, pts[:len(range(0, W + 40, 40))], (59, 35, 20, 110), 2)
    # sun, upper right, with halo rings (stained-glass circles)
    sx, sy = 905, 118
    halo = Image.new("RGBA", img.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    for r in range(96, 42, -6):
        hd.ellipse([(sx - r) * SS, (sy - r) * SS, (sx + r) * SS, (sy + r) * SS],
                   fill=(255, 214, 130, 16))
    img.alpha_composite(halo)
    d = ImageDraw.Draw(img)
    ell(d, [sx - 42, sy - 42, sx + 42, sy + 42], fill=(255, 226, 150, 255),
        outline=INK, width=3)
    # a few birds, kept to the sides
    for bx, by, s in [(150, 90, 1.0), (205, 118, 0.7), (1010, 215, 0.8)]:
        arc(d, [bx - 14 * s, by - 8 * s, bx, by + 6 * s], 200, 340, INK, 2.5)
        arc(d, [bx, by - 8 * s, bx + 14 * s, by + 6 * s], 200, 340, INK, 2.5)
    # distant mesas: low, muted, mostly at the edges so the centre stays clear
    mesa_far = (126, 90, 84, 255)
    poly(d, [(0, 440), (0, 316), (74, 316), (98, 344), (214, 344),
             (248, 378), (330, 440)], fill=mesa_far)
    poly(d, [(1136, 440), (1136, 306), (1058, 306), (1032, 336),
             (916, 336), (878, 378), (800, 440)], fill=mesa_far)
    line(d, [(0, 316), (74, 316)], (196, 150, 116, 255), 5)
    line(d, [(1136, 306), (1058, 306)], (196, 150, 116, 255), 5)
    poly(d, [(330, 440), (430, 416), (706, 416), (800, 440)],
         fill=(168, 128, 104, 110))  # faint far plateau, low contrast
    # gorge: left and right cliffs with rock strata
    left_cliff = [(0, 640), (0, 438), (345, 438), (300, 520), (252, 640)]
    right_cliff = [(1136, 640), (1136, 438), (791, 438), (836, 520), (884, 640)]
    poly(d, left_cliff, fill=(150, 96, 62, 255), outline=INK, width=3)
    poly(d, right_cliff, fill=(150, 96, 62, 255), outline=INK, width=3)
    # inner gorge walls in shadow
    poly(d, [(345, 438), (300, 520), (252, 640), (330, 640), (380, 520),
             (400, 438)], fill=(112, 68, 46, 255))
    poly(d, [(791, 438), (836, 520), (884, 640), (806, 640), (756, 520),
             (736, 438)], fill=(112, 68, 46, 255))
    # gorge floor + river winding to the bottom centre
    poly(d, [(400, 438), (736, 438), (756, 520), (806, 640), (330, 640),
             (380, 520)], fill=(96, 74, 58, 255))
    # rock facets on the gorge floor
    poly(d, [(400, 438), (540, 438), (520, 640), (330, 640), (380, 520)],
         fill=(108, 82, 62, 255))
    poly(d, [(620, 438), (736, 438), (756, 520), (806, 640), (610, 640)],
         fill=(88, 66, 52, 255))
    river = [(550, 452), (586, 452), (592, 505), (566, 552), (580, 640),
             (508, 640), (526, 554), (540, 508)]
    poly(d, river, fill=(64, 150, 150, 255), outline=INK, width=2)
    for rx, ry, rw in [(566, 486, 22), (562, 538, 30), (548, 596, 38)]:
        line(d, [(rx - rw / 2, ry), (rx + rw / 2, ry - 4)],
             (190, 235, 225, 220), 3)
    # strata lines on cliffs
    for i, y in enumerate(range(472, 640, 34)):
        inset = 345 - (y - 438) * 0.46
        line(d, [(0, y), (inset - 6, y + 8)], (110, 66, 40, 170), 4)
        inset_r = 791 + (y - 438) * 0.46
        line(d, [(1136, y), (inset_r + 6, y + 8)], (110, 66, 40, 170), 4)
    # cliff-top ground strips
    rect(d, [0, 428, 348, 444], fill=(196, 140, 82, 255), outline=INK, width=2)
    rect(d, [788, 428, 1136, 444], fill=(196, 140, 82, 255), outline=INK, width=2)
    # fuel station on the left cliff: hut + canopy + pump + drums
    hut(d, 105, 430, 1.7, CREAM, TERRA)
    rect(d, [168, 372, 268, 384], fill=EMBER, outline=INK, width=2.5)  # canopy
    line(d, [(178, 384), (178, 430)], INK, 4)
    line(d, [(258, 384), (258, 430)], INK, 4)
    rr(d, [204, 388, 232, 430], 4, fill=RED, outline=INK, width=2.5)    # pump
    ell(d, [210, 394, 226, 410], fill=CREAM, outline=INK, width=2)
    line(d, [(232, 398), (244, 412), (240, 428)], INK, 3)               # hose
    for dx, col in [(286, ORANGE), (312, TEAL)]:
        rr(d, [dx, 398, dx + 22, 430], 3, fill=col, outline=INK, width=2)
        line(d, [(dx, 408), (dx + 22, 408)], INK, 2)
        line(d, [(dx, 420), (dx + 22, 420)], INK, 2)
    acacia(d, 40, 432, 0.85)
    # village huts on the right cliff
    hut(d, 880, 430, 1.25, SAND, WOOD_D)
    hut(d, 975, 430, 1.55, CREAM, TERRA)
    hut(d, 1075, 430, 1.1, SAND, EMBER)
    acacia(d, 820, 432, 0.7)
    acacia(d, 1115, 432, 0.95)
    # scrub dots on cliff tops
    for _ in range(46):
        x = random.choice([random.uniform(6, 340), random.uniform(796, 1130)])
        y = random.uniform(430, 442)
        ell(d, [x - 4, y - 3, x + 4, y + 3], fill=(110, 128, 66, 255))
    # flatten: background must be fully opaque (alpha washes above
    # composite over a warm base instead of punching alpha holes)
    flat = Image.new("RGBA", img.size, (252, 216, 150, 255))
    flat.alpha_composite(img)
    save(flat, "background.png")


# ---- title -----------------------------------------------------------------
def title():
    W, H = 700, 185
    img, d = canvas(W, H)
    # beam + fulcrum motif above the lettering
    line(d, [(120, 34), (580, 22)], WOOD_D, 10)
    line(d, [(120, 30), (580, 18)], WOOD, 5)
    rr(d, [128, 2, 152, 30], 4, fill=ORANGE, outline=INK, width=2.5)   # drum
    line(d, [(128, 12), (152, 12)], INK, 2)
    poly(d, [(548, 4), (578, 8), (586, 22), (540, 22)], fill=STONE,
         outline=INK, width=2.5)                                       # boulder
    poly(d, [(350, 30), (322, 66), (378, 66)], fill=TERRA, outline=INK, width=3)
    ell(d, [342, 22, 358, 38], fill=GOLD, outline=INK, width=2.5)      # pivot pin
    text = "FULCRUM FUEL"
    size = 84
    while size > 30:
        font = ImageFont.truetype(FONT_BOLD, size * SS)
        box = d.textbbox((0, 0), text, font=font, stroke_width=3 * SS)
        if box[2] - box[0] <= 664 * SS:
            break
        size -= 2
    tw = (box[2] - box[0]) / SS
    x, y = (W - tw) / 2 - box[0] / SS, 62
    # drop shadow, then dark outline, then warm gradient fill via mask
    d.text(((x + 4) * SS, (y + 5) * SS), text, font=font,
           fill=(59, 35, 20, 160), stroke_width=3 * SS,
           stroke_fill=(59, 35, 20, 160))
    d.text((x * SS, y * SS), text, font=font, fill=INK,
           stroke_width=3 * SS, stroke_fill=INK)
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.text((x * SS, y * SS), text, font=font, fill=255)
    grad = Image.new("RGBA", img.size)
    gd = ImageDraw.Draw(grad)
    top, bot = (255, 226, 150), (232, 116, 42)
    y0, y1 = int(58 * SS), int(168 * SS)
    for yy in range(y0, y1):
        t = (yy - y0) / max(1, y1 - y0)
        col = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        gd.line([(0, yy), (img.size[0], yy)], fill=col + (255,))
    img.paste(grad, (0, 0), mask)
    save(img, "title.png")


# ---- card ------------------------------------------------------------------
def card():
    img, d = canvas(260, 300)
    rr(d, [4, 4, 256, 296], 18, fill=(120, 76, 46, 255), outline=INK, width=4)
    rr(d, [16, 16, 244, 284], 12, fill=(252, 238, 210, 255), outline=INK, width=3)
    rr(d, [26, 26, 234, 274], 9, outline=(198, 150, 96, 255), width=2)
    # sun-ray corner ticks
    for cx, cy, dx, dy in [(16, 16, 1, 1), (244, 16, -1, 1),
                           (16, 284, 1, -1), (244, 284, -1, -1)]:
        line(d, [(cx + dx * 6, cy + dy * 22), (cx + dx * 22, cy + dy * 6)],
             GOLD, 4)
    for cx, cy in [(16, 16), (130, 12), (244, 16), (16, 150), (244, 150),
                   (16, 284), (130, 288), (244, 284)]:
        rivet(d, cx, cy, 5)
    save(img, "card.png")


# ---- cargo (200x200 each) ----------------------------------------------------
def cargo_drum():
    img, d = canvas(200, 200)
    shadow(d, 100, 182, 52)
    rr(d, [52, 26, 148, 180], 10, fill=ORANGE, outline=INK, width=5)
    ell(d, [52, 16, 148, 44], fill=(244, 150, 70, 255), outline=INK, width=5)
    ell(d, [78, 22, 96, 34], fill=IRON_D, outline=INK, width=3)  # cap
    for y in (70, 112, 150):
        rect(d, [52, y, 148, y + 10], fill=EMBER, outline=INK, width=3)
    rect(d, [64, 44, 80, 172], fill=(255, 255, 255, 70))         # sheen
    # flame badge (shape only, no text)
    poly(d, [(100, 88), (114, 108), (108, 128), (92, 128), (86, 108)],
         fill=GOLD, outline=INK, width=3)
    save(img, "cargo_drum.png")


def cargo_crate():
    img, d = canvas(200, 200)
    shadow(d, 100, 184, 62)
    rect(d, [34, 44, 166, 180], fill=(178, 128, 76, 255), outline=INK, width=5)
    for y in (78, 112, 146):
        line(d, [(34, y), (166, y)], WOOD_D, 4)
    # frame + cross braces
    for box in ([34, 44, 166, 62], [34, 162, 166, 180],
                [34, 44, 52, 180], [148, 44, 166, 180]):
        rect(d, box, fill=WOOD, outline=INK, width=3)
    line(d, [(52, 62), (148, 162)], WOOD_D, 9)
    line(d, [(148, 62), (52, 162)], WOOD_D, 9)
    for cx, cy in [(43, 53), (157, 53), (43, 171), (157, 171)]:
        rivet(d, cx, cy, 4, fill=IRON)
    save(img, "cargo_crate.png")


def cargo_sack():
    img, d = canvas(200, 200)
    shadow(d, 100, 184, 58)
    poly(d, [(72, 52), (128, 52), (150, 96), (158, 150), (146, 180),
             (54, 180), (42, 150), (50, 96)], fill=(214, 178, 120, 255),
         outline=INK, width=5)
    # gathered neck + tie
    poly(d, [(76, 54), (88, 26), (104, 40), (116, 24), (126, 54)],
         fill=(196, 158, 100, 255), outline=INK, width=4)
    rr(d, [70, 50, 130, 66], 7, fill=EMBER, outline=INK, width=3.5)
    # stitched patch + seams
    rr(d, [76, 104, 126, 146], 6, fill=(232, 202, 148, 255), outline=INK, width=3)
    for x in range(82, 124, 10):
        line(d, [(x, 108), (x + 5, 108)], WOOD_D, 2.5)
        line(d, [(x, 142), (x + 5, 142)], WOOD_D, 2.5)
    arc(d, [58, 76, 142, 178], 20, 160, (170, 134, 84, 255), 3)
    save(img, "cargo_sack.png")


def cargo_jerry():
    img, d = canvas(200, 200)
    shadow(d, 100, 184, 56)
    rr(d, [48, 52, 152, 180], 12, fill=(196, 60, 44, 255), outline=INK, width=5)
    # handle + spout
    rr(d, [66, 30, 134, 58], 10, outline=INK, width=9)
    line(d, [(66, 44), (134, 44)], (150, 44, 34, 255), 7)
    poly(d, [(136, 52), (162, 34), (172, 48), (150, 66)], fill=IRON,
         outline=INK, width=4)
    ell(d, [156, 30, 178, 50], fill=IRON_D, outline=INK, width=3.5)
    # pressed X panel
    rr(d, [66, 76, 134, 162], 8, outline=(140, 40, 30, 255), width=5)
    line(d, [(70, 80), (130, 158)], (140, 40, 30, 255), 6)
    line(d, [(130, 80), (70, 158)], (140, 40, 30, 255), 6)
    rect(d, [58, 62, 70, 170], fill=(255, 255, 255, 60))
    save(img, "cargo_jerry.png")


# ---- scrap counterweights (200x200 each) -------------------------------------
def scrap_stone():
    img, d = canvas(200, 200)
    shadow(d, 100, 184, 64)
    poly(d, [(44, 168), (36, 116), (58, 66), (102, 38), (146, 58),
             (164, 112), (156, 168)], fill=STONE, outline=INK, width=5)
    poly(d, [(58, 66), (102, 38), (118, 84), (78, 104)], fill=(172, 154, 134, 255))
    poly(d, [(118, 84), (146, 58), (164, 112), (130, 140)], fill=STONE_D)
    line(d, [(78, 104), (96, 140), (88, 166)], (90, 76, 62, 255), 3.5)
    line(d, [(130, 140), (112, 164)], (90, 76, 62, 255), 3.5)
    for cx, cy, r in [(76, 84, 6), (134, 96, 5), (104, 128, 4)]:
        ell(d, [cx - r, cy - r, cx + r, cy + r], fill=(128, 110, 94, 255))
    save(img, "scrap_stone.png")


def scrap_iron():
    img, d = canvas(200, 200)
    shadow(d, 100, 184, 66)
    # stacked ingots, trapezoid bars
    def ingot(cx, cy, w, col):
        poly(d, [(cx - w / 2, cy), (cx - w / 2 + 14, cy - 26),
                 (cx + w / 2 - 14, cy - 26), (cx + w / 2, cy)],
             fill=col, outline=INK, width=4)
        line(d, [(cx - w / 2 + 14, cy - 26), (cx + w / 2 - 14, cy - 26)],
             (200, 208, 218, 255), 3)
    ingot(64, 178, 104, IRON_D)
    ingot(138, 178, 104, IRON)
    ingot(100, 150, 112, (122, 132, 146, 255))
    ingot(100, 122, 96, IRON)
    for cx, cy in [(64, 164), (138, 164), (100, 136), (100, 108)]:
        rivet(d, cx, cy, 4, fill=(190, 198, 208, 255))
    save(img, "scrap_iron.png")


def scrap_tyre():
    img, d = canvas(200, 200)
    shadow(d, 100, 186, 62)
    ell(d, [28, 28, 172, 172], fill=(52, 50, 54, 255), outline=INK, width=5)
    ell(d, [48, 48, 152, 152], fill=(74, 72, 78, 255), outline=INK, width=3)
    ell(d, [74, 74, 126, 126], fill=(0, 0, 0, 0), outline=INK, width=4)
    # tread blocks
    for i in range(16):
        a = i * math.pi / 8
        x1, y1 = 100 + 60 * math.cos(a), 100 + 60 * math.sin(a)
        x2, y2 = 100 + 70 * math.cos(a), 100 + 70 * math.sin(a)
        line(d, [(x1, y1), (x2, y2)], (30, 28, 32, 255), 7)
    # rusty rim + hub holes
    ell(d, [76, 76, 124, 124], outline=(168, 110, 66, 255), width=6)
    for i in range(5):
        a = i * 2 * math.pi / 5 - math.pi / 2
        cx, cy = 100 + 15 * math.cos(a), 100 + 15 * math.sin(a)
        ell(d, [cx - 5, cy - 5, cx + 5, cy + 5], fill=IRON_D, outline=INK, width=2)
    arc(d, [40, 36, 130, 110], 140, 250, (255, 255, 255, 90), 8)
    save(img, "scrap_tyre.png")


def scrap_battery():
    img, d = canvas(200, 200)
    shadow(d, 100, 184, 62)
    rr(d, [36, 66, 164, 180], 8, fill=(44, 62, 78, 255), outline=INK, width=5)
    rect(d, [36, 66, 164, 92], fill=(58, 82, 102, 255), outline=INK, width=4)
    # terminals: red + cap, dark - cap (shapes only)
    rect(d, [54, 44, 78, 68], fill=RED, outline=INK, width=4)
    rect(d, [122, 44, 146, 68], fill=IRON_D, outline=INK, width=4)
    line(d, [(60, 56), (72, 56)], CREAM, 4)
    line(d, [(66, 50), (66, 62)], CREAM, 4)
    line(d, [(128, 56), (140, 56)], CREAM, 4)
    # label panel with bolt
    rr(d, [56, 106, 144, 162], 6, fill=GOLD, outline=INK, width=3.5)
    poly(d, [(106, 110), (88, 138), (99, 138), (92, 158), (114, 130),
             (102, 130)], fill=EMBER, outline=INK, width=2.5)
    save(img, "scrap_battery.png")


def scrap_sand():
    img, d = canvas(200, 200)
    shadow(d, 100, 186, 66)
    # two stacked sandbags
    def bag(cx, cy, w, col):
        rr(d, [cx - w / 2, cy - 26, cx + w / 2, cy + 26], 24, fill=col,
           outline=INK, width=5)
        arc(d, [cx - w / 2 + 14, cy - 20, cx + w / 2 - 14, cy + 24],
            15, 165, (140, 116, 74, 255), 3)
        for x in range(int(cx - w / 2 + 22), int(cx + w / 2 - 16), 14):
            line(d, [(x, cy - 17), (x + 6, cy - 17)], WOOD_D, 2.5)
    bag(100, 156, 138, (196, 168, 112, 255))
    bag(96, 106, 126, (214, 186, 128, 255))
    # tied knot on top
    poly(d, [(88, 84), (78, 58), (96, 70), (108, 54), (112, 84)],
         fill=(196, 168, 112, 255), outline=INK, width=4)
    rr(d, [84, 78, 116, 92], 6, fill=TEAL_D, outline=INK, width=3)
    save(img, "scrap_sand.png")


def scrap_gear():
    img, d = canvas(200, 200)
    shadow(d, 100, 188, 58)
    cx, cy, r_out, r_in, teeth = 100, 100, 78, 62, 10
    pts = []
    for i in range(teeth * 4):
        a = i * math.pi / (teeth * 2)
        r = r_out if (i % 4) in (1, 2) else r_in
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    poly(d, pts, fill=(176, 118, 58, 255), outline=INK, width=5)
    ell(d, [cx - 46, cy - 46, cx + 46, cy + 46], fill=(202, 146, 80, 255),
        outline=INK, width=4)
    ell(d, [cx - 20, cy - 20, cx + 20, cy + 20], fill=(0, 0, 0, 0),
        outline=INK, width=5)
    for i in range(5):
        a = i * 2 * math.pi / 5
        hx, hy = cx + 34 * math.cos(a), cy + 34 * math.sin(a)
        ell(d, [hx - 8, hy - 8, hx + 8, hy + 8], fill=(140, 92, 46, 255),
            outline=INK, width=3)
    arc(d, [cx - 58, cy - 58, cx + 30, cy + 30], 130, 235,
        (255, 240, 200, 160), 7)
    save(img, "scrap_gear.png")


# ---- deck + fulcrum ----------------------------------------------------------
def deck():
    img, d = canvas(1024, 64)
    rr(d, [2, 10, 1022, 54], 8, fill=WOOD, outline=INK, width=5)
    # plank segments
    for i in range(1, 16):
        x = 2 + i * 1020 / 16
        line(d, [(x, 12), (x, 52)], WOOD_D, 4)
    line(d, [(6, 24), (1018, 24)], (196, 142, 88, 255), 4)   # top grain
    line(d, [(6, 44), (1018, 44)], WOOD_D, 3)
    # iron end caps + centre pivot plate
    for x0 in (2, 986):
        rr(d, [x0, 8, x0 + 36, 56], 7, fill=IRON, outline=INK, width=4)
    rr(d, [472, 6, 552, 58], 8, fill=IRON_D, outline=INK, width=4)
    ell(d, [498, 20, 526, 48], fill=GOLD, outline=INK, width=4)
    for i in range(16):
        rivet(d, 34 + i * 1020 / 16, 32, 4, fill=IRON)
    save(img, "deck.png")


def fulcrum():
    img, d = canvas(240, 240)
    shadow(d, 120, 228, 92, 9)
    # stone-block triangle, apex (pivot) at top centre
    poly(d, [(120, 26), (216, 224), (24, 224)], fill=STONE, outline=INK, width=6)
    poly(d, [(120, 26), (216, 224), (120, 224)], fill=STONE_D)  # shaded half
    # block courses
    for y, half in [(86, 30), (134, 52), (182, 74)]:
        line(d, [(120 - half, y), (120 + half, y)], (90, 76, 62, 255), 4)
    for x, y in [(104, 110), (140, 110), (84, 158), (120, 158), (156, 158),
                 (64, 204), (120, 204), (176, 204)]:
        line(d, [(x, y - 22), (x, y + 20)], (90, 76, 62, 255), 3.5)
    # iron cap + pivot pin at the apex
    poly(d, [(120, 14), (146, 58), (94, 58)], fill=IRON, outline=INK, width=4)
    ell(d, [104, 8, 136, 40], fill=GOLD, outline=INK, width=4)
    ell(d, [114, 18, 126, 30], fill=INK)
    # base slab
    rr(d, [10, 218, 230, 236], 6, fill=WOOD_D, outline=INK, width=4)
    save(img, "fulcrum.png")


# ---- keeper + station ----------------------------------------------------------
def keeper():
    img, d = canvas(220, 280)
    shadow(d, 110, 268, 56, 9)
    # legs: overalls + boots
    rr(d, [74, 176, 104, 252], 8, fill=TEAL_D, outline=INK, width=4)
    rr(d, [116, 176, 146, 252], 8, fill=TEAL, outline=INK, width=4)
    rr(d, [66, 248, 108, 266], 7, fill=INK, outline=INK, width=3)
    rr(d, [112, 248, 154, 266], 7, fill=INK, outline=INK, width=3)
    # torso: cream shirt + overall bib
    rr(d, [66, 104, 154, 190], 16, fill=CREAM, outline=INK, width=4.5)
    rr(d, [84, 128, 136, 192], 8, fill=TEAL, outline=INK, width=4)
    line(d, [(88, 128), (84, 106)], TEAL_D, 9)
    line(d, [(132, 128), (136, 106)], TEAL_D, 9)
    rivet(d, 90, 136, 4)
    rivet(d, 130, 136, 4)
    rr(d, [98, 152, 122, 176], 4, outline=TEAL_D, width=3.5)  # bib pocket
    # left arm down, right arm raised holding a wrench
    line(d, [(70, 118), (48, 168)], CREAM, 20)
    line(d, [(70, 118), (48, 168)], INK, 23)
    line(d, [(70, 118), (48, 168)], CREAM, 17)
    ell(d, [38, 162, 60, 186], fill=SKIN, outline=INK, width=3.5)
    line(d, [(150, 118), (182, 88)], INK, 23)
    line(d, [(150, 118), (182, 88)], CREAM, 17)
    ell(d, [172, 76, 196, 100], fill=SKIN, outline=INK, width=3.5)
    # wrench in raised hand
    line(d, [(186, 84), (206, 44)], IRON, 11)
    line(d, [(186, 84), (206, 44)], INK, 14)
    line(d, [(186, 84), (206, 44)], IRON, 9)
    arc(d, [190, 18, 222, 52], 300, 190, IRON, 11)
    arc(d, [190, 18, 222, 52], 300, 190, INK, 3)
    # head
    ell(d, [76, 36, 144, 112], fill=SKIN, outline=INK, width=4.5)
    ell(d, [72, 68, 86, 88], fill=SKIN_L, outline=INK, width=3)   # ears
    ell(d, [134, 68, 148, 88], fill=SKIN_L, outline=INK, width=3)
    # cap
    arc(d, [74, 24, 146, 84], 180, 360, ORANGE, 30)
    poly(d, [(76, 56), (144, 56), (138, 34), (82, 34)], fill=ORANGE,
         outline=INK, width=4)
    rr(d, [70, 50, 168, 64], 7, fill=EMBER, outline=INK, width=3.5)  # brim
    ell(d, [103, 26, 117, 40], fill=GOLD, outline=INK, width=2.5)
    # face: eyes, brows, nose, smile, cheeks
    for cx in (96, 124):
        ell(d, [cx - 6, 70, cx + 6, 84], fill=(255, 255, 255, 255),
            outline=INK, width=2.5)
        ell(d, [cx - 2.5, 74, cx + 2.5, 82], fill=INK)
        arc(d, [cx - 9, 60, cx + 9, 74], 200, 340, INK, 3.5)
    line(d, [(110, 82), (106, 92), (112, 94)], (90, 52, 32, 255), 3)
    arc(d, [94, 88, 126, 110], 15, 165, INK, 4)
    ell(d, [82, 88, 96, 98], fill=(232, 140, 90, 140))
    ell(d, [124, 88, 138, 98], fill=(232, 140, 90, 140))
    save(img, "keeper.png")


def station():
    img, d = canvas(360, 280)
    shadow(d, 180, 266, 150, 10)
    # hut
    rect(d, [36, 128, 196, 262], fill=CREAM, outline=INK, width=5)
    for y in (160, 192, 224):
        line(d, [(36, y), (196, y)], (226, 204, 168, 255), 4)
    poly(d, [(22, 132), (116, 66), (210, 132)], fill=TERRA, outline=INK, width=5)
    for i in range(5):  # roof ribs
        x = 48 + i * 34
        line(d, [(x, 124), (116 + (x - 116) * 0.25, 78)], EMBER, 4)
    rr(d, [60, 176, 104, 262], 5, fill=WOOD_D, outline=INK, width=4)  # door
    ell(d, [94, 216, 104, 226], fill=GOLD, outline=INK, width=2.5)
    rr(d, [126, 158, 176, 208], 5, fill=(150, 205, 210, 255), outline=INK, width=4)
    line(d, [(151, 158), (151, 208)], INK, 3.5)
    line(d, [(126, 183), (176, 183)], INK, 3.5)
    line(d, [(132, 202), (158, 164)], (255, 255, 255, 170), 6)
    # canopy on posts, right side
    poly(d, [(196, 118), (348, 118), (336, 142), (206, 142)], fill=EMBER,
         outline=INK, width=5)
    line(d, [(196, 130), (342, 130)], GOLD, 5)
    for x in (222, 326):
        line(d, [(x, 142), (x, 262)], INK, 8)
        line(d, [(x, 142), (x, 262)], IRON, 5)
    # pump under canopy
    rr(d, [248, 168, 300, 262], 9, fill=RED, outline=INK, width=5)
    rr(d, [258, 180, 290, 216], 6, fill=CREAM, outline=INK, width=3.5)
    ell(d, [266, 186, 282, 202], outline=INK, width=3)
    line(d, [(274, 194), (280, 188)], EMBER, 3)
    line(d, [(300, 184), (318, 206), (312, 244)], INK, 6)   # hose
    rr(d, [304, 196, 320, 222], 4, fill=IRON_D, outline=INK, width=3)
    # drums beside hut
    for dx, col in [(206, ORANGE), (206, TEAL)]:
        pass
    rr(d, [204, 214, 234, 262], 4, fill=ORANGE, outline=INK, width=4)
    line(d, [(204, 230), (234, 230)], INK, 3)
    line(d, [(204, 246), (234, 246)], INK, 3)
    save(img, "station.png")


# ---- wind + icons ---------------------------------------------------------------
def wind():
    img, d = canvas(160, 100)
    # cloud puffs trailing left
    for cx, cy, r in [(34, 58, 20), (56, 46, 24), (78, 56, 20)]:
        ell(d, [cx - r, cy - r, cx + r, cy + r], fill=(255, 248, 232, 255),
            outline=INK, width=4)
    rect(d, [20, 52, 92, 78], fill=(255, 248, 232, 255))
    line(d, [(22, 76), (90, 76)], INK, 4)
    # gust streaks + swirl arrow to the right
    for y, x0 in [(30, 66), (50, 84), (70, 70)]:
        line(d, [(x0, y), (128, y)], TEAL, 7)
        line(d, [(x0, y), (128, y)], (255, 248, 232, 255), 3.5)
    arc(d, [112, 8, 148, 42], 270, 150, TEAL_D, 6)  # curl at gust head
    poly(d, [(132, 58), (156, 50), (140, 74)], fill=ORANGE, outline=INK, width=3.5)
    save(img, "wind.png")


def star():
    img, d = canvas(96, 96)
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = 42 if i % 2 == 0 else 18
        pts.append((48 + r * math.cos(a), 50 + r * math.sin(a)))
    poly(d, pts, fill=GOLD, outline=INK, width=4.5)
    poly(d, [(48, 14), (56, 38), (48, 46), (40, 38)], fill=(255, 226, 150, 255))
    save(img, "star.png")


def lock():
    img, d = canvas(80, 100)
    arc(d, [18, 8, 62, 56], 180, 360, IRON_D, 11)
    arc(d, [18, 8, 62, 56], 180, 360, IRON, 6)
    rr(d, [10, 42, 70, 94], 10, fill=GOLD, outline=INK, width=4.5)
    ell(d, [32, 56, 48, 72], fill=INK)
    poly(d, [(36, 66), (44, 66), (46, 84), (34, 84)], fill=INK)
    save(img, "lock.png")


def check():
    img, d = canvas(80, 80)
    ell(d, [4, 4, 76, 76], fill=GREEN, outline=INK, width=4.5)
    line(d, [(22, 42), (36, 56), (60, 26)], INK, 13)
    line(d, [(22, 42), (36, 56), (60, 26)], CREAM, 8)
    save(img, "check.png")


def particle():
    img, d = canvas(32, 32)
    for r, a in [(15, 40), (11, 90), (7, 170), (4, 255)]:
        ell(d, [16 - r, 16 - r, 16 + r, 16 + r], fill=(255, 214, 140, a))
    save(img, "particle.png")


IMAGES = ["background.png", "title.png", "card.png",
          "cargo_drum.png", "cargo_crate.png", "cargo_sack.png",
          "cargo_jerry.png",
          "scrap_stone.png", "scrap_iron.png", "scrap_tyre.png",
          "scrap_battery.png", "scrap_sand.png", "scrap_gear.png",
          "deck.png", "fulcrum.png", "keeper.png", "station.png",
          "wind.png", "star.png", "lock.png", "check.png", "particle.png"]


def main():
    background()
    title()
    card()
    cargo_drum(); cargo_crate(); cargo_sack(); cargo_jerry()
    scrap_stone(); scrap_iron(); scrap_tyre()
    scrap_battery(); scrap_sand(); scrap_gear()
    deck(); fulcrum(); keeper(); station(); wind()
    star(); lock(); check(); particle()
    with open(os.path.join(ART, "atlas.atlas"), "w") as f:
        for name in IMAGES:
            f.write('images {\n  image: "/art/%s"\n}\n' % name)
    print("atlas.atlas:", len(IMAGES), "images")


if __name__ == "__main__":
    main()
