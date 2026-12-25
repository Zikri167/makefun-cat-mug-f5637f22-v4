#!/usr/bin/env python3
"""Deterministic flat editorial illustration: calm tuxedo cat + tipped mug.
Writes the same PNG to /output/entry.png and to final.png next to this
script, wherever it is run from; each destination is attempted on its own."""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter

S = 3                      # supersample factor
W = H = 1024
random.seed(20261225)      # fixed seed: fully deterministic

# palette
CREAM_TOP = (250, 238, 218)
CREAM_BOT = (243, 222, 190)
FLOOR = (236, 205, 164)
RUG = (232, 190, 143)
RUG_EDGE = (219, 168, 118)
INK = (38, 34, 38)         # tuxedo black
INK_SOFT = (58, 52, 58)
FUR_LINE = (92, 84, 92)
WHITE = (252, 248, 240)
CREAM_FUR = (246, 238, 224)
PINK = (232, 138, 148)
PINK_DARK = (205, 102, 116)
AMBER = (226, 158, 52)
AMBER_DARK = (176, 108, 26)
RED = (196, 48, 42)
RED_DARK = (150, 32, 30)
RED_LIGHT = (224, 96, 84)
COFFEE = (96, 52, 26)
COFFEE_DARK = (66, 34, 16)
COFFEE_LIGHT = (146, 90, 48)
SHADOW = (196, 158, 110)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), **kw)


def smooth_poly(d, points, fill):
    """Filled polygon with rounded joints (circles at vertices)."""
    d.polygon(pts(points), fill=fill)


def thick_line(d, points, width, fill):
    d.line(pts(points), fill=fill, width=int(sc(width)), joint="curve")
    for x, y in (points[0], points[-1]):
        ellipse(d, x, y, width / 2, width / 2, fill=fill)


def blob_points(cx, cy, rx, ry, wobbles):
    """Irregular closed blob from (angle_deg, radius_scale) wobbles."""
    out = []
    n = 72
    for i in range(n):
        a = 2 * math.pi * i / n
        scale = 1.0
        for ang, amp, width in wobbles:
            da = abs((math.degrees(a) - ang + 180) % 360 - 180)
            scale += amp * math.exp(-(da / width) ** 2)
        out.append((cx + rx * scale * math.cos(a),
                    cy + ry * scale * math.sin(a)))
    return out


def main():
    img = Image.new("RGB", (W * S, H * S), CREAM_TOP)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- background: warm cream gradient + floor band ----
    for y in range(H * S):
        t = y / (H * S)
        c = tuple(int(CREAM_TOP[i] + (CREAM_BOT[i] - CREAM_TOP[i]) * t)
                  for i in range(3))
        d.line([(0, y), (W * S, y)], fill=c)
    d.rectangle(box(0, 792, W, H), fill=FLOOR)
    d.line(pts([(0, 792), (W, 792)]), fill=(226, 192, 146), width=int(sc(3)))

    # rug the scene sits on
    ellipse(d, 512, 862, 472, 128, fill=RUG)
    d.ellipse(box(512 - 472, 862 - 128, 512 + 472, 862 + 128),
              outline=RUG_EDGE, width=int(sc(5)))
    ellipse(d, 512, 862, 420, 104, outline=(226, 178, 128), width=int(sc(3)))

    # soft halo disc framing the innocent face
    ellipse(d, 368, 378, 292, 292, fill=(246, 227, 197))
    ellipse(d, 368, 378, 292, 292, outline=(238, 212, 172), width=int(sc(4)))

    # soft shadows
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    ellipse(sd, 368, 908, 215, 40, fill=SHADOW + (150,))
    ellipse(sd, 792, 872, 190, 36, fill=SHADOW + (150,))
    shadow = shadow.filter(ImageFilter.GaussianBlur(sc(14)))
    img.paste(Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB"),
              (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- spilled coffee (under the mug, in front of the rug) ----
    puddle = blob_points(782, 892, 198, 56,
                         [(0, 0.22, 34), (48, 0.16, 26), (105, -0.10, 30),
                          (150, 0.30, 40), (205, 0.14, 30), (262, -0.08, 34),
                          (305, 0.16, 30), (340, 0.26, 26)])
    smooth_poly(d, puddle, COFFEE)
    inner = blob_points(758, 890, 128, 32,
                        [(20, 0.22, 36), (140, 0.26, 40), (250, -0.06, 30),
                         (320, 0.18, 32)])
    smooth_poly(d, inner, COFFEE_DARK)
    # glossy streaks on the puddle
    thick_line(d, [(682, 880), (736, 872), (788, 876)], 7, COFFEE_LIGHT)
    thick_line(d, [(742, 910), (800, 905)], 6, COFFEE_LIGHT)
    # droplets / splashes
    for cx, cy, r in [(566, 902, 13), (606, 936, 9), (968, 838, 11),
                      (982, 902, 8), (918, 948, 10), (700, 952, 7),
                      (540, 856, 7), (996, 862, 6)]:
        ellipse(d, cx, cy, r, r * 0.72, fill=COFFEE)
        ellipse(d, cx - r * 0.3, cy - r * 0.25, r * 0.32, r * 0.22,
                fill=COFFEE_LIGHT)

    # ================= CAT (large, left-centre, sitting upright) ==========
    cx = 362
    # haunches
    ellipse(d, cx - 138, 792, 92, 118, fill=INK)
    ellipse(d, cx + 138, 792, 92, 118, fill=INK)
    # body: upright pear
    body = []
    for i in range(61):
        a = 2 * math.pi * i / 60
        rx = 172 + 26 * max(0.0, math.sin(a))          # wider at the base
        body.append((cx + rx * math.cos(a), 672 + 228 * math.sin(a)))
    smooth_poly(d, body, INK)
    # subtle fur sheen on the flanks
    for sx, flip in [(cx - 148, 1), (cx + 148, -1)]:
        for k in range(3):
            y0 = 620 + k * 74
            thick_line(d, [(sx, y0), (sx + flip * 10, y0 + 26)], 5,
                       FUR_LINE + (70,))

    # white chest bib tapering up to the chin
    chest = [(cx, 448), (cx + 80, 536), (cx + 106, 664), (cx + 84, 762),
             (cx + 34, 812), (cx, 826), (cx - 34, 812), (cx - 84, 762),
             (cx - 106, 664), (cx - 80, 536)]
    smooth_poly(d, chest, WHITE)
    # chest fluff zigzag at the bottom of the bib
    for k in range(-2, 3):
        bx = cx + k * 30
        smooth_poly(d, [(bx - 15, 786), (bx + 15, 786), (bx, 828)], WHITE)

    # tail curled neatly around the front of the base, white tip showing
    tail = [(cx - 186 + 372 * (i / 40.0),
             872 + 30 * math.sin(math.pi * (i / 40.0)) - 10 * (i / 40.0))
            for i in range(41)]
    thick_line(d, tail, 46, INK)
    thick_line(d, tail[-4:], 46, WHITE)
    thick_line(d, [(x, y - 23) for x, y in tail[2:-2]], 5, FUR_LINE + (150,))

    # front legs, side by side, white paws planted neatly
    for lx in (cx - 62, cx + 62):
        d.rounded_rectangle(box(lx - 38, 622, lx + 38, 884),
                            radius=sc(30), fill=INK)
        thick_line(d, [(lx - 20, 660), (lx - 20, 800)], 5, FUR_LINE + (90,))
        ellipse(d, lx, 888, 46, 30, fill=WHITE)          # paw
        d.ellipse(box(lx - 46, 858, lx + 46, 918),
                  outline=(214, 200, 182), width=int(sc(3)))
        for tx in (-16, 16):                              # toe lines
            thick_line(d, [(lx + tx, 884), (lx + tx, 906)], 4,
                       (196, 182, 166))

    # ears (behind head top corners)
    for ear, inner_ear in [([(202, 288), (254, 104), (326, 216)],
                            [(232, 252), (262, 152), (304, 222)]),
                           ([(522, 288), (470, 104), (398, 216)],
                            [(492, 252), (462, 152), (420, 222)])]:
        smooth_poly(d, ear, INK)
        smooth_poly(d, inner_ear, PINK)

    # head
    ellipse(d, cx, 338, 182, 166, fill=INK)

    # white muzzle + chin (the tuxedo blaze)
    ellipse(d, cx - 52, 428, 66, 54, fill=WHITE)
    ellipse(d, cx + 52, 428, 66, 54, fill=WHITE)
    ellipse(d, cx, 462, 58, 40, fill=WHITE)
    smooth_poly(d, [(cx - 17, 398), (cx + 17, 398), (cx, 452)], WHITE)

    # big round innocent eyes staring straight at the viewer
    for ex in (cx - 72, cx + 72):
        ellipse(d, ex, 332, 47, 51, fill=WHITE)            # sclera hint
        ellipse(d, ex, 334, 41, 45, fill=AMBER)            # iris
        ellipse(d, ex, 334, 41, 45, outline=AMBER_DARK, width=int(sc(4)))
        ellipse(d, ex, 336, 24, 28, fill=(24, 20, 22))     # huge round pupil
        ellipse(d, ex - 13, 316, 11, 13, fill=WHITE)       # catchlights
        ellipse(d, ex + 14, 352, 6, 7, fill=WHITE)
        # calm upper lid line
        d.arc(box(ex - 50, 282, ex + 50, 386), start=198, end=342,
              fill=INK_SOFT, width=int(sc(7)))
    # faint raised brows: pure innocence
    for ex in (cx - 72, cx + 72):
        d.arc(box(ex - 44, 238, ex + 44, 306), start=205, end=335,
              fill=FUR_LINE, width=int(sc(6)))

    # nose + tiny mouth
    smooth_poly(d, [(cx - 19, 414), (cx + 19, 414), (cx, 438)], PINK_DARK)
    ellipse(d, cx - 6, 419, 7, 4, fill=(240, 170, 178))
    d.arc(box(cx - 34, 424, cx + 2, 466), start=15, end=150,
          fill=(120, 92, 92), width=int(sc(5)))
    d.arc(box(cx - 2, 424, cx + 34, 466), start=30, end=165,
          fill=(120, 92, 92), width=int(sc(5)))

    # whiskers, neat and level
    for flip in (-1, 1):
        for k, (dy, tilt) in enumerate([(-16, -14), (2, 0), (20, 14)]):
            x0 = cx + flip * 62
            y0 = 424 + dy
            thick_line(d, [(x0, y0),
                           (cx + flip * 150, y0 + tilt * 0.5),
                           (cx + flip * 228, y0 + tilt)], 5,
                       (214, 198, 176, 240))

    # ================= MUG (big, red, knocked on its side) ================
    mug = Image.new("RGBA", (sc(560), sc(560)), (0, 0, 0, 0))
    md = ImageDraw.Draw(mug, "RGBA")
    # handle first (behind body edge), on the right when upright
    md.arc(box(290, 192, 486, 376), start=268, end=92,
           fill=RED_DARK, width=int(sc(40)))
    md.arc(box(290, 192, 486, 376), start=268, end=92,
           fill=RED, width=int(sc(28)))
    # body
    md.rounded_rectangle(box(150, 128, 392, 428), radius=sc(34), fill=RED)
    md.rectangle(box(150, 128, 392, 190), fill=RED)
    # base ring
    ellipse(md, 271, 428, 121, 30, fill=RED_DARK)
    ellipse(md, 271, 420, 121, 30, fill=RED)
    # shading + highlight stripe
    md.rounded_rectangle(box(150, 128, 198, 428), radius=sc(30),
                         fill=RED_DARK)
    md.rounded_rectangle(box(228, 152, 254, 402), radius=sc(13),
                         fill=RED_LIGHT)
    # rim + coffee surface inside the mouth
    ellipse(md, 271, 130, 121, 34, fill=(250, 240, 226))
    ellipse(md, 271, 132, 104, 27, fill=COFFEE_DARK)
    ellipse(md, 238, 126, 42, 10, fill=COFFEE_LIGHT)
    # tip it over: rotate CCW so the mouth faces left-down, handle on top
    mug = mug.rotate(101, resample=Image.BICUBIC, expand=True)
    img.paste(mug, (int(sc(448)), int(sc(378))), mug)
    d = ImageDraw.Draw(img, "RGBA")

    # a few coffee drips still leaving the rim
    # coffee still pouring from the lower rim into the puddle
    thick_line(d, [(632, 796), (638, 832), (656, 862)], 16, COFFEE)
    thick_line(d, [(628, 806), (633, 838)], 5, COFFEE_LIGHT)
    for cx2, cy2, r in [(612, 824, 7), (622, 852, 5)]:
        ellipse(d, cx2, cy2, r, r * 1.25, fill=COFFEE)

    # ---- paper texture: fine deterministic speckle ----
    tex = Image.new("RGBA", img.size, (0, 0, 0, 0))
    td = ImageDraw.Draw(tex)
    for _ in range(26000):
        x = random.uniform(0, W * S)
        y = random.uniform(0, H * S)
        r = random.uniform(0.8, 2.2) * S / 2
        tone = random.choice([(120, 92, 60, 14), (255, 252, 244, 16),
                              (160, 124, 84, 10)])
        td.ellipse([x - r, y - r, x + r, y + r], fill=tone)
    img = Image.alpha_composite(img.convert("RGBA"), tex).convert("RGB")

    img = img.resize((W, H), Image.LANCZOS)
    destinations = [
        "/output/entry.png",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "final.png"),
    ]
    for out in destinations:
        try:
            parent = os.path.dirname(out)
            if parent:
                os.makedirs(parent, exist_ok=True)
            img.save(out, "PNG")
            print(out)
        except Exception as exc:
            print(f"could not write {out}: {exc}")


if __name__ == "__main__":
    main()
