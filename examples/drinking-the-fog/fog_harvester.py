#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Drinking the fog — a Nature-style conceptual schematic, drawn with Python + Skia.

Design thesis:
    A desert beetle turns a pattern of wettability into drinking water.
    Tell that story at three scales — dune, surface, device — in the restrained
    visual language of a scientific figure: warm paper, precise labels, a cool
    fog palette and one coral accent for the hydrophilic surface.

All visible text is English. The illustration is conceptual and not to scale.

Run:
    python fog_harvester.py --out out
    python fog_harvester.py --only png --out out
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path
import random
import sys

import skia

# Works both inside the repository example folder and as a copied standalone demo.
HERE = Path(__file__).resolve().parent
for _p in (HERE, HERE.parent / "scripts", HERE.parent.parent / "scripts"):
    if (_p / "skia_kit.py").exists():
        sys.path.insert(0, str(_p))
        break
import skia_kit as k


# ---------------------------------------------------------------------------
# Format, palette, type
# ---------------------------------------------------------------------------
W, H = 1800, 1200

PAPER = "#F7F3EB"
PAPER_LIGHT = "#FCFAF5"
INK = "#10343E"
INK_SOFT = "#36555D"
MUTED = "#60797E"
RULE = "#14343D"
TEAL = "#14747C"
TEAL_BRIGHT = "#23A1A4"
TEAL_DARK = "#1C8589"
AQUA = "#4CCFD0"
CORAL = "#E47A5B"
CORAL_DEEP = "#BC5B40"
SAND_LIGHT = "#F5E0AE"
SAND = "#D8A364"

ARIAL = k.find_font(["arial.ttf", "Arial.ttf", "Helvetica.ttf", "Helvetica.ttc",
                     "LiberationSans-Regular.ttf", "DejaVuSans.ttf"])
ARIAL_BOLD = k.find_font(["arialbd.ttf", "Arial Bold.ttf", "Arial Bold.ttf",
                          "Helvetica-Bold.ttf", "LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"])
ARIAL_ITALIC = k.find_font(["ariali.ttf", "Arial Italic.ttf", "Helvetica-Oblique.ttf",
                            "LiberationSans-Italic.ttf", "DejaVuSans-Oblique.ttf"])
GEORGIA_ITALIC = k.find_font(["georgiai.ttf", "Georgia Italic.ttf", "georgiai.ttf",
                              "Times New Roman Italic.ttf", "DejaVuSerif-Italic.ttf"])


def sans(size, bold=False):
    return k.font(ARIAL_BOLD if bold else ARIAL, float(size))


def italic_species(size):
    return k.font(GEORGIA_ITALIC, float(size))


def txt(c, s, x, y, size=22, color=INK_SOFT, *, bold=False, align="left",
        tracking=0.0, alpha=1.0):
    """Draw text with Arial. y is the baseline. Returns width in px."""
    f = sans(size, bold)
    p = k.fill(color, alpha)
    if tracking:
        return k.tracked_text(c, s, x, y, f, p, tracking, align)
    return k.draw_text(c, s, x, y, f, p, align)


def heading(c, x, y, letter, title):
    """Small bold panel letter in an ink circle + sentence-case panel title."""
    c.drawCircle(x, y, 19, k.fill(INK))
    k.draw_text(c, letter, x, y + 8.8, sans(24, True), k.fill("#FFFFFF"), "center")
    txt(c, title, x + 33, y + 9.5, 27.5, INK, bold=True)


def draw_drop(c, cx, cy, r, *, alpha=1.0, sx=1.0, sy=1.0, rot=0.0,
              outline=True, highlight=True):
    """Glass-like vector water droplet, built from a radial gradient + specular glint."""
    c.save()
    c.translate(cx, cy)
    if rot:
        c.rotate(rot)
    c.scale(sx, sy)
    p = k.fill("#FFFFFF")
    p.setShader(k.radial_gradient((-0.34 * r, -0.40 * r), 1.68 * r, [
        (0.00, "#E3FFFB", alpha), (0.24, "#A4F6EF", alpha),
        (0.52, "#54D9D9", alpha), (0.78, "#20A8BC", alpha),
        (1.00, "#0A7894", alpha),
    ]))
    c.drawCircle(0, 0, r, p)
    if outline:
        c.drawCircle(0, 0, r, k.stroke("#0A586C", max(0.8, r * 0.075), 0.42 * alpha))
    if highlight:
        hr = skia.Rect.MakeLTRB(-0.57 * r, -0.62 * r, -0.06 * r, -0.25 * r)
        c.drawOval(hr, k.fill("#FFFFFF", 0.66 * alpha))
        c.drawCircle(0.36 * r, 0.44 * r, 0.14 * r, k.fill("#C7FFF7", 0.38 * alpha))
    c.restore()


def arrowhead(c, tip_x, tip_y, angle_deg, size, color=CORAL, alpha=1.0):
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    bx, by = tip_x - ux * size, tip_y - uy * size
    p = skia.Path()
    p.moveTo(tip_x, tip_y)
    p.lineTo(bx + nx * size * 0.42, by + ny * size * 0.42)
    p.lineTo(bx - nx * size * 0.42, by - ny * size * 0.42)
    p.close()
    c.drawPath(p, k.fill(color, alpha))


# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
def draw_header(c):
    c.drawRoundRect(skia.Rect.MakeLTRB(80, 45, 111, 50.5), 2.7, 2.7,
                    k.fill(CORAL, 0.96))
    k.tracked_text(c, "BIOMIMETIC MATERIALS   ·   CONCEPTUAL SCHEMATIC", 122, 65,
                   sans(17.2, True), k.fill(TEAL_DARK, 0.96), 2.75)

    # The last word carries the teal of the water; everything else is ink.
    f_title = sans(95, True)
    x0, baseline = 75, 168
    lead = "Drinking the "
    w_lead = k.draw_text(c, lead, x0, baseline, f_title, k.fill(INK))
    tp = k.fill(TEAL)
    tp.setShader(k.linear_gradient([(x0 + w_lead, 0), (x0 + w_lead + 190, 0)], [
        (0.0, "#126A74"), (1.0, "#1E8E95"),
    ]))
    k.draw_text(c, "fog", x0 + w_lead, baseline, f_title, tp)

    txt(c, "How a desert beetle turns a patterned surface into fresh water.",
        80, 220, 30.0, INK_SOFT)

    k.tracked_text(c, "FIGURE 02", 1720, 66, sans(19.5, True),
                   k.fill(CORAL_DEEP, 0.95), 3.1, "right")
    k.tracked_text(c, "BIOMIMICRY  ·  WATER HARVESTING", 1720, 97,
                   sans(15.8, True), k.fill(MUTED, 0.98), 2.35, "right")

    c.drawLine(80, 248, 1720, 248, k.stroke(INK, 1.15, 0.21, cap="butt"))
    c.drawLine(80, 248, 187, 248, k.stroke(CORAL, 3.0, 0.96, cap="butt"))


# ---------------------------------------------------------------------------
# Panel a — the natural scene
# ---------------------------------------------------------------------------
def _ridge_from_cubics(anchors):
    p = skia.Path()
    p.moveTo(*anchors[0])
    for seg in anchors[1:]:
        p.cubicTo(*[float(v) for v in seg])
    return p


FAR_RIDGE = _ridge_from_cubics([
    (40, 770),
    (170, 746, 230, 701, 310, 706),
    (375, 710, 402, 745, 458, 745),
    (520, 745, 570, 712, 640, 720),
    (716, 729, 770, 760, 850, 758),
    (902, 757, 952, 734, 1040, 742),
])

MID_RIDGE = _ridge_from_cubics([
    (40, 907),
    (135, 893, 174, 858, 225, 843),
    (277, 827, 318, 838, 364, 859),
    (406, 878, 449, 901, 505, 895),
    (561, 888, 577, 861, 636, 840),
    (693, 819, 740, 826, 790, 832),
    (861, 841, 910, 808, 962, 794),
    (984, 788, 1000, 790, 1040, 796),
])

FG_RIDGE = _ridge_from_cubics([
    (40, 1062),
    (166, 1025, 234, 970, 304, 942),
    (393, 906, 485, 866, 570, 835),
    (642, 809, 707, 790, 776, 789),
    (842, 788, 900, 797, 954, 815),
    (977, 823, 995, 831, 1040, 839),
])


def _closed_to_bottom(ridge, bottom):
    p = skia.Path(ridge)
    p.lineTo(1040, bottom)
    p.lineTo(40, bottom)
    p.close()
    return p


FAR_CLOSED = _closed_to_bottom(FAR_RIDGE, 900)
MID_CLOSED = _closed_to_bottom(MID_RIDGE, 1150)
FG_CLOSED = _closed_to_bottom(FG_RIDGE, 1140)


def draw_fog(c):
    """Layered mist: broad translucent ribbons, a bright curl, fine floating droplets."""
    # A soft cool bloom entering from the left.
    p = k.fill("#B9E0D9")
    p.setShader(k.radial_gradient((150, 598), 475, [
        (0.0, "#A8DAD3", 0.58), (0.50, "#BFE3DD", 0.26), (1.0, "#D7ECE6", 0.0),
    ]))
    c.drawCircle(150, 598, 475, p)

    # Broad back bank, flowing as one long S-curve across the dunes.
    fog1 = skia.Path()
    fog1.moveTo(40, 548)
    fog1.cubicTo(128, 522, 212, 451, 327, 467)
    fog1.cubicTo(402, 478, 440, 530, 520, 522)
    fog1.cubicTo(593, 514, 638, 461, 718, 473)
    fog1.cubicTo(774, 482, 798, 526, 862, 514)
    fog1.cubicTo(912, 504, 948, 479, 1035, 492)
    fog1.lineTo(1035, 706)
    fog1.cubicTo(947, 693, 875, 711, 780, 698)
    fog1.cubicTo(689, 685, 625, 700, 541, 693)
    fog1.cubicTo(430, 685, 342, 663, 247, 692)
    fog1.cubicTo(162, 718, 120, 708, 40, 708)
    fog1.close()
    p = k.fill("#A9D9D4")
    p.setShader(k.linear_gradient([(40, 0), (1010, 0)], [
        (0.00, "#96CFCB", 0.95), (0.24, "#ADDAD5", 0.89),
        (0.50, "#C3E3DD", 0.68), (0.74, "#D4EAE3", 0.39),
        (1.00, "#E6F2EC", 0.00),
    ]))
    c.drawPath(fog1, p)

    # A brighter inner curl gives the bank volume.
    fog2 = skia.Path()
    fog2.moveTo(40, 610)
    fog2.cubicTo(150, 590, 221, 541, 317, 558)
    fog2.cubicTo(381, 571, 436, 609, 513, 599)
    fog2.cubicTo(599, 587, 635, 552, 703, 566)
    fog2.cubicTo(758, 578, 780, 601, 848, 590)
    fog2.lineTo(903, 600)
    fog2.cubicTo(833, 644, 748, 662, 650, 647)
    fog2.cubicTo(569, 635, 522, 664, 448, 651)
    fog2.cubicTo(359, 634, 311, 613, 229, 645)
    fog2.cubicTo(157, 672, 95, 672, 40, 666)
    fog2.close()
    p = k.fill("#EFFBF6")
    p.setShader(k.linear_gradient([(40, 0), (910, 0)], [
        (0.00, "#F8FDFA", 0.56), (0.36, "#F5FCF8", 0.43),
        (0.72, "#F7FCF8", 0.19), (1.00, "#F7FCF8", 0.00),
    ]))
    c.drawPath(fog2, p)

    # Fine watercolour-like wisps, kept fully vector as stroke paths.
    for path, width, alpha in [
        ("M 92,528 C 174,504 225,476 298,474 C 352,473 385,506 436,521", 4.2, 0.37),
        ("M 138,654 C 208,624 278,603 355,608 C 428,612 480,639 548,631", 5.0, 0.27),
        ("M 414,542 C 476,557 528,553 581,524 C 619,503 658,488 702,495", 3.4, 0.34),
    ]:
        wisp = skia.Path()
        nums = [float(v) for v in path.replace("M", "").replace("C", "").replace(",", " ").split()]
        wisp.moveTo(nums[0], nums[1])
        for j in range(2, len(nums), 6):
            wisp.cubicTo(*nums[j:j + 6])
        c.drawPath(wisp, k.stroke("#F9FEFB", width, alpha))


def draw_fog_droplets(c):
    rng = random.Random(717)
    # Suspended fog droplets: denser at left, vanishing toward the dune crest.
    for _ in range(148):
        x = 86 + (rng.random() ** 1.45) * 700
        y = 512 + rng.gauss(0, 1) * 74 + 0.025 * (x - 300)
        if y < 487 or y > 700:
            continue
        r = rng.uniform(0.65, 2.3) * (0.8 + 0.4 * (1 - (x - 86) / 700))
        if rng.random() < 0.56:
            c.drawCircle(x, y, r, k.fill("#F8FDF8", rng.uniform(0.30, 0.62)))
        else:
            c.drawCircle(x, y, r * 0.9, k.fill("#4AADB0", rng.uniform(0.21, 0.46)))
        if r > 1.9 and rng.random() < 0.35:
            c.drawCircle(x - r * 0.3, y - r * 0.3, r * 0.3, k.fill("#FFFFFF", 0.62))

    # Three slightly larger drops make the implied direction of travel readable.
    for x, y, r in [(228, 592, 3.6), (354, 550, 2.8), (505, 581, 3.0),
                    (565, 527, 2.2), (642, 555, 2.4)]:
        draw_drop(c, x, y, r, alpha=0.88)
    # A few directional wind strokes above the bank.
    for x, y, length, alpha in [(130, 590, 76, .55), (247, 573, 57, .45),
                                (347, 548, 53, .38), (443, 572, 42, .32)]:
        c.drawLine(x, y, x + length, y, k.stroke("#258D93", 2.0, alpha))
        arrowhead(c, x + length + 8, y, 0, 11, TEAL_DARK, alpha)


def draw_beetle(c, ox=798, oy=700):
    """A side-view desert beetle (genus *Stenocara*), drawn entirely with paths.

    The dorsal bumps are highlighted in coral, the same colour used in panel b
    for hydrophilic summits.  This is a natural-history illustration simplified
    for a schematic: three walking legs in the visible plane, no pixel textures.
    """
    # Soft contact shadow on the sand.
    c.save()
    c.translate(ox + 30, oy + 104)
    c.scale(1.0, 0.115)
    p = k.fill("#5A3825")
    p.setShader(k.radial_gradient((0, 0), 175, [
        (0.0, "#5A3825", 0.50), (0.45, "#5A3825", 0.26), (1.0, "#5A3825", 0.0),
    ]))
    c.drawCircle(0, 0, 175, p)
    c.restore()

    c.save()
    c.translate(ox, oy)

    # ---- legs (behind the body) ------------------------------------------
    ink_leg = "#0C2733"
    # Front leg
    up = skia.Path()
    up.moveTo(-78, 25)
    up.cubicTo(-92, 31, -104, 40, -118, 43)
    up.cubicTo(-130, 46, -136, 54, -137, 64)
    up.cubicTo(-137.5, 72, -136, 78, -139, 84)
    foot = skia.Path()
    foot.moveTo(-139, 84)
    foot.cubicTo(-140, 89, -144, 96, -150, 103)
    c.drawPath(up, k.stroke(ink_leg, 8.1, 1.0))
    c.drawPath(foot, k.stroke(ink_leg, 4.5, 1.0))
    c.drawPath(up, k.stroke("#3B7A83", 1.45, 0.46))
    c.drawLine(-150, 103, -158, 106, k.stroke(ink_leg, 2.0, 0.92))
    c.drawLine(-150, 103, -152, 110, k.stroke(ink_leg, 2.0, 0.92))

    # Mid leg
    up = skia.Path()
    up.moveTo(-32, 32)
    up.cubicTo(-45, 37, -56, 48, -67, 53)
    up.cubicTo(-76, 58, -82, 67, -80, 77)
    up.cubicTo(-79, 81, -77, 86, -74, 89)
    foot = skia.Path()
    foot.moveTo(-74, 89)
    foot.cubicTo(-66, 92, -56, 95, -50, 97)
    c.drawPath(up, k.stroke(ink_leg, 8.1, 1.0))
    c.drawPath(foot, k.stroke(ink_leg, 4.5, 1.0))
    c.drawPath(up, k.stroke("#3B7A83", 1.45, 0.46))
    c.drawLine(-50, 97, -43, 102, k.stroke(ink_leg, 2.0, 0.92))
    c.drawLine(-50, 97, -56, 104, k.stroke(ink_leg, 2.0, 0.92))

    # Hind leg
    up = skia.Path()
    up.moveTo(45, 46)
    up.cubicTo(55, 53, 70, 60, 82, 65)
    up.cubicTo(91, 73, 88, 80, 86, 84)
    foot = skia.Path()
    foot.moveTo(86, 84)
    foot.cubicTo(90, 89, 94, 93, 98, 97)
    c.drawPath(up, k.stroke(ink_leg, 8.4, 1.0))
    c.drawPath(foot, k.stroke(ink_leg, 4.5, 1.0))
    c.drawPath(up, k.stroke("#3B7A83", 1.45, 0.46))
    c.drawLine(98, 97, 106, 100, k.stroke(ink_leg, 2.0, 0.92))
    c.drawLine(98, 97, 95, 105, k.stroke(ink_leg, 2.0, 0.92))

    # Small spines on the tibiae: three tiny, tapered dashes per leg.
    for x, y, dx, dy in [(-128, 58, -7, -2), (-125, 66, -7, 1), (-128, 72, -6, 3),
                          (-73, 63, -7, -2), (-78, 71, -6, 1), (-78, 79, -7, 3),
                          (80, 70, 6, -4), (84, 77, 7, -2), (85, 84, 7, 3)]:
        c.drawLine(x, y, x + dx, y + dy, k.stroke(ink_leg, 2.0, 0.86))

    # ---- antennae ---------------------------------------------------------
    ant = skia.Path()
    ant.moveTo(-114, -33)
    ant.cubicTo(-139, -47, -153, -62, -172, -57)
    ant.cubicTo(-182, -54, -184, -48, -179, -43)
    c.drawPath(ant, k.stroke("#0D2833", 4.7, 1.0))
    c.drawCircle(-179, -43, 3.0, k.fill("#0D2833"))
    ant2 = skia.Path()
    ant2.moveTo(-111, -26)
    ant2.cubicTo(-133, -34, -146, -42, -162, -34)
    c.drawPath(ant2, k.stroke("#1B4651", 3.6, 0.95))
    c.drawCircle(-162, -34, 2.4, k.fill("#1B4651"))

    # ---- head -------------------------------------------------------------
    head = skia.Path()
    head.moveTo(-131, -15)
    head.cubicTo(-132, -34, -112, -48, -89, -43)
    head.cubicTo(-76, -39, -71, -21, -77, -5)
    head.cubicTo(-86, 12, -107, 20, -121, 10)
    head.cubicTo(-128, 5, -131, -5, -131, -15)
    head.close()
    p = k.fill("#16424E")
    p.setShader(k.linear_gradient([(-122, -43), (-90, 20)], [
        (0.0, "#2A6E77"), (0.44, "#164856"), (1.0, "#0A2735"),
    ]))
    c.drawPath(head, p)
    c.drawPath(head, k.stroke("#061B27", 1.6, 0.72))
    # Compound eye: a narrow dark oval with one restrained, tiny glint.
    c.save()
    c.rotate(-12, -114.5, -23.5)
    c.drawOval(skia.Rect.MakeLTRB(-121, -28.5, -108, -18.5), k.fill("#061A25", 0.98))
    c.drawCircle(-116.4, -25.6, 1.15, k.fill("#D5F7ED", 0.60))
    c.restore()
    # Fine grooves around the head capsule.
    c.drawPath(_qcurve(-126, -7, -115, -3, -111, 6), k.stroke("#6CA8A1", 1.2, 0.32))
    c.drawPath(_qcurve(-125, -39, -99, -42, -83, -25), k.stroke("#8AC9BB", 1.4, 0.40))
    # Mandible hint.
    mouth = skia.Path()
    mouth.moveTo(-131, 3)
    mouth.quadTo(-142, 8, -133, 13)
    c.drawPath(mouth, k.stroke("#0A2531", 3.0, 0.9))

    # ---- pronotum (thoracic shield) --------------------------------------
    pro = skia.Path()
    pro.moveTo(-106, -5)
    pro.cubicTo(-98, -33, -69, -54, -42, -50)
    pro.cubicTo(-23, -45, -16, -22, -22, 2)
    pro.cubicTo(-29, 22, -49, 33, -74, 27)
    pro.cubicTo(-89, 23, -101, 10, -106, -5)
    pro.close()
    p = k.fill("#175260")
    p.setShader(k.linear_gradient([(-95, -52), (-22, 34)], [
        (0.00, "#378B92"), (0.27, "#226A77"), (0.64, "#144453"),
        (1.00, "#0C2D3D"),
    ]))
    c.drawPath(pro, p)
    c.drawPath(pro, k.stroke("#061B27", 2.0, 0.85))
    # Specular rim and small punctures.
    rim = skia.Path()
    rim.moveTo(-101, -8)
    rim.cubicTo(-93, -32, -67, -51, -43, -46)
    c.drawPath(rim, k.stroke("#B5E2D5", 2.1, 0.56))
    for x, y, r in [(-79, -21, 1.3), (-65, -30, 1.1), (-55, -21, 1.4), (-45, -9, 1.2),
                    (-83, 5, 1.4), (-63, 7, 1.2), (-44, 13, 1.1)]:
        c.drawCircle(x, y, r, k.fill("#A8DFD5", 0.30))
    # A soft central furrow across the pronotum.
    furrow = skia.Path()
    furrow.moveTo(-67, -43)
    furrow.cubicTo(-55, -24, -47, -1, -45, 22)
    c.drawPath(furrow, k.stroke("#062532", 1.5, 0.32))

    # ---- elytra (hard wing cases) ----------------------------------------
    ely = skia.Path()
    ely.moveTo(-27, 10)
    ely.cubicTo(-27, -24, 0, -55, 42, -64)
    ely.cubicTo(84, -73, 128, -52, 151, -15)
    ely.cubicTo(168, 10, 168, 39, 139, 55)
    ely.cubicTo(111, 69, 62, 64, 20, 51)
    ely.cubicTo(-5, 43, -25, 30, -27, 10)
    ely.close()
    p = k.fill("#155463")
    p.setShader(k.linear_gradient([(6, -67), (96, 68)], [
        (0.00, "#2A7B84"), (0.24, "#1C5B6A"), (0.55, "#124150"),
        (0.82, "#0A2B3D"), (1.00, "#071F2D"),
    ]))
    c.drawPath(ely, p)
    c.drawPath(ely, k.stroke("#061B27", 2.2, 0.92))

    # Rim light from the fog, and the warm bounce from the sand below.
    rim = skia.Path()
    rim.moveTo(-23, 7)
    rim.cubicTo(-21, -23, 3, -51, 42, -60)
    rim.cubicTo(82, -68, 122, -49, 146, -16)
    c.drawPath(rim, k.stroke("#B5E3D5", 2.3, 0.62))
    bounce = skia.Path()
    bounce.moveTo(139, 55)
    bounce.cubicTo(111, 69, 62, 64, 20, 51)
    bounce.cubicTo(-5, 43, -25, 30, -27, 12)
    c.drawPath(bounce, k.stroke("#EDC58A", 2.1, 0.35))

    # Longitudinal striae on the elytra, deliberately low contrast.
    for d, alpha in [
        ("M -20,0 C 10,-30 61,-52 102,-46 C 130,-40 148,-20 154,0", .22),
        ("M -16,12 C 10,-17 64,-37 106,-30 C 132,-25 148,-8 155,12", .18),
        ("M -7,26 C 25,-3 70,-20 109,-14 C 130,-10 146,2 154,23", .16),
        ("M 6,39 C 40,16 76,0 113,4 C 130,6 140,14 148,32", .14),
        ("M 22,49 C 55,32 88,20 117,22 C 126,23 134,28 140,37", .12),
    ]:
        pp = skia.Path()
        nums = [float(v) for v in d.replace("M", "").replace("C", "").replace(",", " ").split()]
        pp.moveTo(nums[0], nums[1])
        for j in range(2, len(nums), 6):
            pp.cubicTo(*nums[j:j + 6])
        c.drawPath(pp, k.stroke("#ABDED2", 1.25, alpha))

    # Tiny punctures along the grooves.
    rng = random.Random(2201)
    for _ in range(48):
        x = rng.uniform(-5, 145)
        # Only draw in the lower two-thirds, where the surface has thickness.
        y = rng.uniform(6, 48)
        if ely.contains(x, y) and x < 128:
            c.drawCircle(x, y, rng.uniform(0.7, 1.5), k.fill("#A4DACD", rng.uniform(.10, .25)))

    # Dorsal bumps, coloured coral like the hydrophilic summits in panel b.
    bumps = [(9, -42, 5.6, -11), (31, -55, 6.1, -10), (53, -62, 6.4, -7),
             (77, -65, 6.5, -4), (100, -59, 6.0, 5), (121, -48, 5.6, 13),
             (139, -33, 5.0, 22)]
    for x, y, rx, deg in bumps:
        c.save()
        c.translate(x, y)
        c.rotate(deg)
        p = k.fill(CORAL)
        p.setShader(k.linear_gradient([(0, -rx * .8), (0, rx * .8)], [
            (0.0, "#FFD0A9"), (0.42, "#EF9977"), (1.0, "#C9674A"),
        ]))
        c.drawOval(skia.Rect.MakeLTRB(-rx, -rx * .70, rx, rx * .70), p)
        c.drawPath(_arc_like(rx * .78, rx * .42), k.stroke("#FFF0D7", 1.0, 0.52))
        c.restore()

    # Two small fog droplets caught on the bumps.
    draw_drop(c, 35, -63, 4.4, alpha=0.98)
    draw_drop(c, 83, -71, 5.6, alpha=0.98)

    # Magnification callout b drawn in the beetle's local space, over the back.
    ring = skia.Path()
    ring.addOval(skia.Rect.MakeLTRB(48, -94, 126, -35))
    c.drawPath(ring, k.stroke(CORAL, 2.4, 0.95))
    c.drawCircle(126, -92, 15.5, k.fill(CORAL))
    k.draw_text(c, "b", 126, -84.0, sans(22, True), k.fill("#FFFFFF"), "center")

    c.restore()


def _qcurve(x0, y0, cx, cy, x1, y1):
    p = skia.Path()
    p.moveTo(x0, y0)
    p.quadTo(cx, cy, x1, y1)
    return p


def _arc_like(rx, ry):
    """Small highlight arc used on the beetle bumps."""
    p = skia.Path()
    p.moveTo(-rx, 0)
    p.quadTo(0, -ry * 2.2, rx, -ry * 0.1)
    return p


def draw_scene_a(c):
    box = skia.Rect.MakeLTRB(80, 280, 1010, 1100)
    rr = skia.RRect.MakeRectXY(box, 24, 24)
    c.save()
    c.clipRRect(rr, skia.ClipOp.kIntersect, True)

    # Sky: cool mist on the left, a warm clearing around the low sun.
    p = k.fill("#E8EFE9")
    p.setShader(k.linear_gradient([(80, 280), (960, 800)], [
        (0.00, "#D2E7E3"), (0.36, "#E3ECE4"), (0.67, "#F1EADB"),
        (0.87, "#F4E2C2"), (1.00, "#F2D7AC"),
    ]))
    c.drawRect(box, p)

    sunx, suny = 836, 450
    p = k.fill("#FFD6A5")
    p.setShader(k.radial_gradient((sunx, suny), 260, [
        (0.0, "#FFD6A1", 0.62), (0.25, "#FAD7AA", 0.38),
        (0.60, "#F6DDBB", 0.14), (1.0, "#F6DDBB", 0.0),
    ]))
    c.drawCircle(sunx, suny, 260, p)
    p = k.fill("#F6D2A5")
    p.setShader(k.linear_gradient([(sunx, suny - 82), (sunx, suny + 82)], [
        (0.0, "#FFE1B8"), (0.55, "#F7CFA1"), (1.0, "#F1BD91"),
    ]))
    c.drawCircle(sunx, suny, 82, p)
    c.drawCircle(sunx, suny, 82, k.stroke("#FFF3DC", 1.6, 0.44))
    c.drawCircle(sunx, suny, 106, k.stroke("#FFF2D9", 1.0, 0.23))

    # Far dune first; the fog bank then partly swallows it.
    p = k.fill("#DCD4C1")
    p.setShader(k.linear_gradient([(0, 700), (0, 900)], [
        (0.0, "#E8DDC9"), (0.55, "#DDD0B8"), (1.0, "#CBBDA2"),
    ]))
    c.drawPath(FAR_CLOSED, p)
    c.drawPath(FAR_RIDGE, k.stroke("#FFF1DA", 1.6, 0.35))

    draw_fog(c)
    draw_fog_droplets(c)

    # Mid + foreground dunes, grass, shadow, beetle.
    draw_dunes_from_mid(c)
    c.restore()

    # Fine border of the panel.
    c.drawRoundRect(box, 24, 24, k.stroke(INK, 1.2, 0.16))

    # Panel heading sits on the clear sky.
    heading(c, 80 + 36, 280 + 39, "a", "Fog arrives on the wind")
    txt(c, "Namib dune crest  ·  dawn", 80 + 57, 280 + 74, 18.5, MUTED, alpha=0.96)

    # Small label in the fog bank, with a wind arrow.
    px0, py0, px1, py1 = 122, 690, 392, 734
    c.drawRoundRect(skia.Rect.MakeLTRB(px0, py0, px1, py1), 22, 22,
                    k.fill(PAPER_LIGHT, 0.78))
    k.tracked_text(c, "FOG-LADEN WIND", 141, 719.5, sans(16.4, True),
                   k.fill("#20686F", 0.97), 2.05)
    c.drawLine(318, 712, 366, 712, k.stroke(CORAL, 2.1, 0.95))
    arrowhead(c, 376, 712, 0, 11, CORAL, 0.97)

    # Species label, on the sunlit sand below the beetle.
    txt_species = "Stenocara sp."
    k.draw_text(c, txt_species, 133, 1038, italic_species(31), k.fill(INK, 0.96))
    txt(c, "fog-basking desert beetle", 135, 1064, 19.2, "#254B56", alpha=0.93)


def draw_dunes_from_mid(c):
    """The lower half of the scene, split out so it stays readable."""
    # Mid dune with contour echoes.
    p = k.fill("#CEB189")
    p.setShader(k.linear_gradient([(0, 790), (0, 1040)], [
        (0.0, "#E2CA9F"), (0.44, "#D2B185"), (1.0, "#B89468"),
    ]))
    c.drawPath(MID_CLOSED, p)
    c.save()
    c.clipPath(MID_CLOSED, skia.ClipOp.kIntersect, True)
    for dy, alpha in [(9, .16), (22, .12), (38, .09), (58, .07), (86, .05)]:
        c.save()
        c.translate(0, dy)
        c.drawPath(MID_RIDGE, k.stroke("#8B603C", 1.55, alpha))
        c.restore()
    c.restore()
    c.drawPath(MID_RIDGE, k.stroke("#FFF2D9", 2.0, 0.55))

    # Thin mist separates the two warm land masses.
    p = k.fill("#F2F7EF")
    p.setShader(k.linear_gradient([(0, 800), (0, 982)], [
        (0.0, "#EAF3ED", 0.0), (0.46, "#EEF5EF", 0.27), (1.0, "#EEF5EF", 0.0),
    ]))
    c.drawRect(skia.Rect.MakeLTRB(80, 800, 1010, 982), p)

    # Foreground dune.
    p = k.fill(SAND)
    p.setShader(k.linear_gradient([(0, 786), (0, 1100)], [
        (0.00, "#F5DDA9"), (0.14, "#EFC98B"), (0.34, "#E3B273"),
        (0.56, "#D09B60"), (0.78, "#B98455"), (1.00, "#9E6D47"),
    ]))
    c.drawPath(FG_CLOSED, p)
    c.save()
    c.clipPath(FG_CLOSED, skia.ClipOp.kIntersect, True)
    p = k.fill("#7B472C")
    p.setShader(k.linear_gradient([(430, 790), (990, 1120)], [
        (0.0, "#FFE4AF", 0.12), (0.45, "#B36F3D", 0.0),
        (0.77, "#83502F", 0.16), (1.0, "#523022", 0.27),
    ]))
    c.drawRect(skia.Rect.MakeLTRB(80, 786, 1010, 1100), p)
    for dy, alpha, width in [
        (13, .16, 1.25), (27, .13, 1.35), (44, .115, 1.5), (65, .10, 1.65),
        (91, .088, 1.7), (122, .076, 1.9), (159, .068, 2.0), (202, .061, 2.2),
        (252, .055, 2.35), (308, .045, 2.5), (370, .036, 2.7),
    ]:
        c.save()
        c.translate(0, dy)
        c.drawPath(FG_RIDGE, k.stroke("#8D5935", width, alpha))
        c.restore()
    c.drawPath(FG_RIDGE, k.stroke("#FFF1CC", 2.7, 0.86))
    c.restore()

    rng = random.Random(1104)
    for _ in range(115):
        x = rng.uniform(114, 980)
        y = rng.uniform(835, 1092)
        if not FG_CLOSED.contains(x, y):
            continue
        c.drawCircle(x, y, rng.uniform(0.5, 1.3),
                     k.fill("#FFEFC9", rng.uniform(0.11, 0.34)))

    # Two dry grass tufts, deliberate small silhouettes.
    for x, y, s, seed in [(246, 974, 1.08, 33), (541, 854, 0.82, 78)]:
        _grass_tuft(c, x, y, s, seed)

    # Broad soft shadow then the beetle.
    c.save()
    c.translate(828, 806)
    c.scale(1.0, 0.12)
    p = k.fill("#5A3825")
    p.setShader(k.radial_gradient((0, 0), 178, [
        (0.0, "#5F3B27", 0.42), (0.45, "#5F3B27", 0.21), (1.0, "#5F3B27", 0.0),
    ]))
    c.drawCircle(0, 0, 178, p)
    c.restore()
    draw_beetle(c)


def _grass_tuft(c, x, y, s, seed):
    rng = random.Random(seed)
    for i in range(8):
        a = math.radians(-60 + i * 17 + rng.uniform(-7, 7))
        length = rng.uniform(24, 52) * s
        tipx = x + math.sin(a) * length
        tipy = y - math.cos(a) * length + rng.uniform(-2, 8) * s
        p = skia.Path()
        p.moveTo(x + rng.uniform(-2.5, 2.5) * s, y)
        p.quadTo(x + math.sin(a) * length * .50 + rng.uniform(-4, 4) * s,
                 y - math.cos(a) * length * .56, tipx, tipy)
        c.drawPath(p, k.stroke(rng.choice(["#8B613B", "#A37043", "#765538"]),
                               rng.uniform(1.6, 2.6) * s, rng.uniform(.50, .82)))
    c.drawOval(skia.Rect.MakeLTRB(x - 10 * s, y - 2.6 * s, x + 10 * s, y + 3.2 * s),
               k.fill("#8A5D38", 0.45))


# ---------------------------------------------------------------------------
# Panel b — wettability at the beetle's surface
# ---------------------------------------------------------------------------
B_CARD = skia.Rect.MakeLTRB(1060, 280, 1720, 696)
B_CENTERS = [1158.0, 1299.0, 1440.0, 1581.0]
B_HALF = 70.5
B_VALLEY = 617.0
B_AMP = 58.0


def b_surface_y(x):
    # Nearest bump centre: rounded cosine humps with valleys in between.
    d = min(abs(x - c) for c in B_CENTERS)
    if d >= B_HALF:
        return B_VALLEY
    t = d / B_HALF
    return B_VALLEY - B_AMP * (0.5 + 0.5 * math.cos(math.pi * t))


def draw_panel_b(c):
    c.drawRoundRect(B_CARD, 20, 20, k.fill(PAPER_LIGHT, 0.82))
    c.drawRoundRect(B_CARD, 20, 20, k.stroke(INK, 1.05, 0.15))
    heading(c, 1060 + 36, 280 + 39, "b", "A surface that sorts water")
    txt(c, "Classic wettability-contrast model", 1128, 360, 18.5, MUTED, alpha=0.98)

    # A faint tinted "lens" area behind the surface diagram.
    lens = skia.Rect.MakeLTRB(1087, 373, 1694, 649)
    p = k.fill("#EAF3EF")
    p.setShader(k.linear_gradient([(0, 373), (0, 649)], [
        (0.0, "#E6F2EF", 0.70), (0.54, "#EDF5F1", 0.62), (1.0, "#F6F2E9", 0.20),
    ]))
    c.drawRoundRect(lens, 15, 15, p)

    # The beetle in panel a faces left, so the magnified inset keeps the same
    # orientation: droplets are caught on the right and roll off toward the mouth
    # on the left. The small arrows between stage names make that direction explicit.
    stage_labels = [("ROLL OFF", B_CENTERS[0]), ("COALESCE", B_CENTERS[1]),
                    ("GROW", B_CENTERS[2]), ("CATCH", B_CENTERS[3])]
    f_stage = sans(14.6, True)
    for lab, cx in stage_labels:
        k.tracked_text(c, lab, cx, 401, f_stage, k.fill("#206E75", 0.94), 1.9, "center")
    for (left_lab, left_cx), (right_lab, right_cx) in zip(stage_labels, stage_labels[1:]):
        x1 = right_cx - k.text_width(f_stage, right_lab, 1.9) / 2 - 8
        x2 = left_cx + k.text_width(f_stage, left_lab, 1.9) / 2 + 8
        if x1 - x2 > 14:
            c.drawLine(x1, 396.5, x2 + 6, 396.5, k.stroke("#3B9298", 1.75, 0.83))
            arrowhead(c, x2, 396.5, 180, 7.2, "#3B9298", 0.89)

    # Fog droplets descending from above; they thin out as they are captured.
    rng = random.Random(820)
    for _ in range(112):
        x = rng.uniform(1095, 1691)
        y = rng.uniform(411, 555)
        # Slightly fewer above the roll-off end; droplets are thickest where
        # the surface is still catching fog.
        if x < 1210 and rng.random() < 0.38:
            continue
        r = rng.uniform(0.7, 2.0)
        c.drawCircle(x, y, r, k.fill(rng.choice(["#34A8B0", "#55C4C4", "#FDFEFB"]),
                                    rng.uniform(0.16, 0.44)))

    # Falling streamlines: short, faint dashes leading the eye to the surface.
    for x0, y0, y1 in [(1160, 412, 516), (1301, 420, 503), (1442, 414, 493), (1583, 415, 487)]:
        for yy in range(y0, y1, 10):
            c.drawLine(x0, yy, x0, yy + 3.5, k.stroke("#25949B", 1.3, 0.25))

    # Shell body.
    xs = list(range(1086, 1695, 2))
    top_y = [b_surface_y(x) for x in xs]
    body = skia.Path()
    body.moveTo(xs[0], B_VALLEY + 6)
    for x, y in zip(xs, top_y):
        if x == xs[0]:
            body.lineTo(x, y)
        else:
            body.lineTo(x, y)
    body.lineTo(xs[-1], 648)
    body.lineTo(xs[0], 648)
    body.close()

    p = k.fill("#13424F")
    p.setShader(k.linear_gradient([(0, 545), (0, 650)], [
        (0.00, "#216675"), (0.36, "#154757"), (0.76, "#0D3343"), (1.0, "#08232F"),
    ]))
    c.drawPath(body, p)

    # Subtle inner glow following each hump — reads as volume without blur.
    for cx in B_CENTERS:
        c.save()
        c.clipPath(body, skia.ClipOp.kIntersect, True)
        p = k.fill("#55B8B1")
        p.setShader(k.radial_gradient((cx - 12, 566), 78, [
            (0.0, "#6CCDC1", 0.22), (0.5, "#4CA7A7", 0.08), (1.0, "#4CA7A7", 0.0),
        ]))
        c.drawCircle(cx - 12, 566, 78, p)
        c.restore()

    # Surface chemistry: a coral cap on each summit, petrol in the valleys.
    for cx in B_CENTERS:
        span = 31.0
        pts = []
        for i in range(25):
            xx = cx - span + 2 * span * i / 24
            pts.append((xx, b_surface_y(xx) - 2.0))
        cap = skia.Path()
        cap.moveTo(pts[0][0], pts[0][1])
        for xx, yy in pts[1:]:
            cap.lineTo(xx, yy)
        c.drawPath(cap, k.stroke(CORAL, 8.0, 0.98))
    # Overall crisp rim at the shoulders and valleys.
    ridge = skia.Path()
    ridge.moveTo(xs[0], top_y[0])
    for x, y in zip(xs[1:], top_y[1:]):
        ridge.lineTo(x, y)
    c.drawPath(ridge, k.stroke("#8ED4CA", 1.6, 0.52))
    # Re-draw the hydrophilic caps above that subtle outline so coral stays clean.
    for cx in B_CENTERS:
        span = 30.0
        cap = skia.Path()
        for i in range(25):
            xx = cx - span + 2 * span * i / 24
            yy = b_surface_y(xx) - 2.5
            if i == 0:
                cap.moveTo(xx, yy)
            else:
                cap.lineTo(xx, yy)
        c.drawPath(cap, k.stroke(CORAL, 7.0, 1.0))
        c.drawPath(cap, k.stroke("#FFC2A5", 1.2, 0.45))

    # Annotations in the lens: hydrophilic summit + hydrophobic valley.
    # Summit annotation (left, above first peak)
    c.drawCircle(1138, 451, 4.5, k.fill(CORAL))
    txt(c, "Hydrophilic", 1150, 448, 19.0, "#924B35", bold=True)
    txt(c, "summit", 1150, 471, 19.0, "#924B35")
    # Leader from label down to the clean right shoulder of the first summit,
    # away from the large rolling droplet.
    leader = skia.Path()
    leader.moveTo(1178, 479)
    leader.cubicTo(1180, 505, 1180, 531, 1180, 558)
    c.drawPath(leader, k.stroke(CORAL_DEEP, 1.7, 0.78))
    arrowhead(c, 1180, 567, 90, 8.5, CORAL_DEEP, 0.82)

    # Valley annotation (right, above fourth bump, pointing down-left to valley 3-4)
    c.drawCircle(1573, 451, 4.5, k.fill("#154556"))
    txt(c, "Hydrophobic", 1585, 448, 19.0, "#143F4C", bold=True)
    txt(c, "valley", 1585, 471, 19.0, "#143F4C")
    vx = (B_CENTERS[2] + B_CENTERS[3]) / 2
    leader = skia.Path()
    leader.moveTo(1584, 480)
    leader.cubicTo(1573, 520, 1548, 579, 1517, 607)
    c.drawPath(leader, k.stroke("#165460", 1.7, 0.78))
    # Land the arrow exactly in the trough between bumps 3 and 4 (x = 1510.5).
    arrowhead(c, 1511, 615, 124.6, 8.5, "#165460", 0.82)

    # Droplets progress from right to left, matching the beetle's orientation.
    # Rightmost peak: catch — a constellation of tiny beads.
    for dx, r in [(-24, 3.0), (-15, 4.2), (-5, 3.4), (6, 5.0), (17, 3.0),
                  (-9, 2.1), (14, 2.0), (23, 2.2)]:
        cy = b_surface_y(B_CENTERS[3] + dx) - r * 0.80
        draw_drop(c, B_CENTERS[3] + dx, cy, r, outline=(r >= 3.6), highlight=(r >= 3.0))
    # Next peak: growth — two small beads and one larger drop.
    for dx, r in [(-29, 4.6), (-17, 5.5), (0, 8.8), (14, 4.6), (25, 3.0)]:
        cy = b_surface_y(B_CENTERS[2] + dx) - r * 1.05
        draw_drop(c, B_CENTERS[2] + dx, cy, r)
    # Next peak: coalescence — one big drop beside its neighbours.
    for dx, r in [(-25, 5.1), (-1, 14.0), (23, 6.2)]:
        cy = b_surface_y(B_CENTERS[1] + dx) - r * 1.05
        draw_drop(c, B_CENTERS[1] + dx, cy, r)
    # Leftmost peak: roll-off — an elongated heavier drop sliding down the left
    # shoulder, toward the head and mouthparts (which lie to the left in panel a).
    drop_x, drop_y = B_CENTERS[0] - 18, b_surface_y(B_CENTERS[0] - 18) - 18.0
    draw_drop(c, drop_x, drop_y, 18.0, sx=1.0, sy=1.07, rot=-19)
    # A coral roll-off arrow along the left flank, to the mouthparts.
    roll = skia.Path()
    roll.moveTo(1127, 561)
    roll.cubicTo(1110, 568, 1099, 584, 1093, 594)
    c.drawPath(roll, k.stroke(CORAL_DEEP, 2.8, 0.95))
    arrowhead(c, 1089, 605, 124, 12.5, CORAL_DEEP, 0.96)
    txt(c, "to mouth", 1095, 642, 16.5, CORAL_DEEP, bold=True)

    # Legend strip below the diagram.
    ly = 675
    c.drawCircle(1101, ly - 6.5, 5.5, k.fill(CORAL))
    txt(c, "Hydrophilic summit", 1115, ly, 18.5, INK_SOFT)
    c.drawCircle(1340, ly - 6.5, 5.5, k.fill("#124454"))
    txt(c, "Hydrophobic valley", 1354, ly, 18.5, INK_SOFT)
    c.drawCircle(1585, ly - 6.5, 5.5, k.fill("#2BA6B5"))
    txt(c, "Fog droplet", 1599, ly, 18.5, INK_SOFT)


# ---------------------------------------------------------------------------
# Panel c — bioinspired device
# ---------------------------------------------------------------------------
C_CARD = skia.Rect.MakeLTRB(1060, 718, 1720, 1100)


def draw_panel_c(c):
    c.drawRoundRect(C_CARD, 20, 20, k.fill(PAPER_LIGHT, 0.82))
    c.drawRoundRect(C_CARD, 20, 20, k.stroke(INK, 1.05, 0.15))
    heading(c, 1060 + 36, 718 + 39, "c", "From surface to harvester")
    k.tracked_text(c, "DESIGN TRANSLATION", 1700, 763, sans(14.2, True),
                   k.fill(CORAL_DEEP, 0.95), 1.8, "right")

    # Lift the whole apparatus a few pixels so the vial has breathing room.
    c.save()
    c.translate(0, -6)

    # A soft fog bloom at the left of the device.
    p = k.fill("#BEE3DE")
    p.setShader(k.radial_gradient((1120, 891), 125, [
        (0.0, "#BFE4DE", 0.55), (0.55, "#D8EDE7", 0.28), (1.0, "#E9F3EF", 0.0),
    ]))
    c.drawCircle(1120, 891, 125, p)

    # Fog droplets drifting into the patterned collector.
    rng = random.Random(434)
    for _ in range(58):
        x = 1087 + (rng.random() ** 1.1) * 165
        y = 822 + rng.random() * 121
        r = rng.uniform(0.8, 2.6)
        c.drawCircle(x, y, r, k.fill(rng.choice(["#2F9FA9", "#62CFCC", "#F8FDFA"]),
                                    rng.uniform(0.24, 0.55)))
    for x, y, r in [(1094, 879, 4.2), (1118, 852, 3.1), (1134, 916, 3.4),
                    (1100, 934, 2.7), (1153, 830, 2.5)]:
        draw_drop(c, x, y, r, alpha=0.95)

    # ---- patterned collector plate ---------------------------------------
    c.save()
    c.translate(1148, 862)
    c.rotate(17)
    Wp, Hp = 282.0, 31.0
    # underside thickness
    c.drawRoundRect(skia.Rect.MakeLTRB(1.0, 6.0, Wp + 1.0, Hp + 6.0), 11, 11,
                    k.fill("#174753", 0.27))
    plate_rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0, 0, Wp, Hp), 11, 11)
    c.save()
    c.clipRRect(plate_rr, skia.ClipOp.kIntersect, True)
    p = k.fill("#D7ECE6")
    p.setShader(k.linear_gradient([(0, 0), (0, Hp)], [
        (0.0, "#E8F5EF"), (0.45, "#B7DCD8"), (1.0, "#5FA9AC"),
    ]))
    c.drawRect(skia.Rect.MakeLTRB(0, 0, Wp, Hp), p)

    # Alternating wettable (coral) and non-wettable (petrol) stripes.
    n = 10
    gap = 3.6
    pad = 5.0
    stripe_w = (Wp - 2 * pad - (n - 1) * gap) / n
    for i in range(n):
        x0 = pad + i * (stripe_w + gap)
        sh = CORAL if i % 2 == 0 else "#176170"
        if i % 2 == 0:
            p = k.fill(CORAL)
            p.setShader(k.linear_gradient([(0, 0), (0, Hp)], [
                (0.0, "#F2A482"), (0.5, "#E47A5B"), (1.0, "#C35E48"),
            ]))
        else:
            p = k.fill("#176170")
            p.setShader(k.linear_gradient([(0, 0), (0, Hp)], [
                (0.0, "#2A7F88"), (0.5, "#176170"), (1.0, "#0D4353"),
            ]))
        c.drawRoundRect(skia.Rect.MakeLTRB(x0, 3.0, x0 + stripe_w, Hp - 3.0),
                        stripe_w * 0.34, stripe_w * 0.34, p)
    # Light catching the top edge of the plate.
    p = k.fill("#FFFFFF")
    p.setShader(k.linear_gradient([(0, 0), (0, 14)], [
        (0.0, "#FFFFFF", 0.33), (1.0, "#FFFFFF", 0.0),
    ]))
    c.drawRect(skia.Rect.MakeLTRB(0, 0, Wp, 14), p)
    c.restore()
    c.drawRoundRect(skia.Rect.MakeLTRB(0, 0, Wp, Hp), 11, 11,
                    k.stroke("#0C3947", 1.7, 0.72))

    # Small droplets first, then the growing / merging ones.
    for x, y, r in [(25, -2.8, 2.6), (42, -3.8, 3.5), (58, -3.0, 2.4)]:
        draw_drop(c, x, y, r, outline=False)
    draw_drop(c, 86, -10.5, 11.5)
    draw_drop(c, 127, -7.4, 8.0)
    draw_drop(c, 143, -7.8, 6.4)
    draw_drop(c, 195, -12.2, 14.0)
    # The large drop leans downhill and begins to release a small satellite drop.
    draw_drop(c, 250, -13.4, 18.0, sx=1.05, sy=0.96, rot=8)
    draw_drop(c, 276, -5.0, 5.3)
    # Tiny water glints.
    for x, y, r in [(109, -11.5, 2.4), (165, -5.3, 3.0), (225, -6.5, 2.1)]:
        draw_drop(c, x, y, r, outline=False)
    c.restore()

    # ---- droplets falling into a funnel and vial -------------------------
    # A slender dashed guide-line follows the gravity-driven transfer.
    path = skia.Path()
    path.moveTo(1424, 946)
    path.cubicTo(1460, 958, 1466, 972, 1480, 981)
    c.drawPath(path, k.stroke("#238D99", 2.6, 0.62))
    arrowhead(c, 1483, 983, 55, 11, "#238D99", 0.75)
    for x, y, r in [(1430, 957, 4.0), (1451, 970, 4.8), (1473, 976, 3.7)]:
        draw_drop(c, x, y, r)

    # Funnel bowl.
    bowl = skia.Path()
    bowl.moveTo(1424, 988)
    bowl.lineTo(1538, 988)
    bowl.cubicTo(1528, 994, 1508, 1002, 1497, 1015)
    bowl.lineTo(1465, 1015)
    bowl.cubicTo(1454, 1002, 1434, 994, 1424, 988)
    bowl.close()
    p = k.fill("#D4ECE8")
    p.setShader(k.linear_gradient([(1424, 0), (1538, 0)], [
        (0.0, "#B5E2DE", 0.92), (0.55, "#E4F6F1", 0.92), (1.0, "#9DD6D6", 0.92),
    ]))
    c.drawPath(bowl, p)
    c.drawPath(bowl, k.stroke("#1D6B77", 2.1, 0.86))
    c.drawOval(skia.Rect.MakeLTRB(1424, 980, 1538, 996),
               k.fill("#F7FCFA", 0.72))
    c.drawOval(skia.Rect.MakeLTRB(1424, 980, 1538, 996),
               k.stroke("#1D6B77", 2.0, 0.88))
    c.drawLine(1470, 1003, 1484, 1003, k.stroke("#2E8993", 1.8, 0.5))

    # Vial: a narrow neck, shoulder, body, and water with a curved meniscus.
    vial = skia.Path()
    vial.moveTo(1468, 1014)
    vial.lineTo(1468, 1031)
    vial.cubicTo(1468, 1038, 1448, 1040, 1448, 1053)
    vial.lineTo(1448, 1080)
    vial.cubicTo(1448, 1088, 1455, 1092, 1463, 1092)
    vial.lineTo(1502, 1092)
    vial.cubicTo(1511, 1092, 1518, 1087, 1518, 1078)
    vial.lineTo(1518, 1053)
    vial.cubicTo(1518, 1040, 1499, 1038, 1499, 1031)
    vial.lineTo(1499, 1014)
    vial.close()
    p = k.fill("#F2FAF7")
    p.setAlpha(194)
    c.drawPath(vial, p)
    c.save()
    c.clipPath(vial, skia.ClipOp.kIntersect, True)
    p = k.fill("#55CED0")
    p.setShader(k.linear_gradient([(0, 1054), (0, 1092)], [
        (0.0, "#93E8E0"), (0.45, "#3DC4CB"), (1.0, "#1596AD"),
    ]))
    c.drawRect(skia.Rect.MakeLTRB(1440, 1066, 1524, 1094), p)
    top = skia.Path()
    top.moveTo(1445, 1064)
    top.cubicTo(1462, 1058, 1498, 1074, 1521, 1065)
    top.lineTo(1521, 1073)
    top.cubicTo(1498, 1081, 1462, 1066, 1445, 1072)
    top.close()
    c.drawPath(top, k.fill("#B9F6EE", 0.76))
    c.drawLine(1449, 1066, 1449, 1086, k.stroke("#D7FBF6", 2.1, 0.55))
    c.restore()
    c.drawPath(vial, k.stroke("#1E6B78", 2.1, 0.88))
    # lip and small graduation ticks
    c.drawRoundRect(skia.Rect.MakeLTRB(1466, 1012, 1501, 1019), 3.5, 3.5,
                    k.fill("#F9FCF7", 0.96))
    c.drawRoundRect(skia.Rect.MakeLTRB(1466, 1012, 1501, 1019), 3.5, 3.5,
                    k.stroke("#1E6B78", 2.0, 0.88))
    for yy, ln in [(1049, 12), (1059, 8), (1069, 12), (1079, 8)]:
        c.drawLine(1506 - ln, yy, 1506, yy, k.stroke("#286671", 1.5, 0.58))
    for x, y, r in [(1471, 1082, 2.0), (1486, 1077, 1.3), (1495, 1086, 1.7)]:
        c.drawCircle(x, y, r, k.fill("#D7FDF6", 0.5))

    # Tiny drop arriving at the funnel.
    draw_drop(c, 1484, 982, 3.4)
    c.restore()

    # ---- three-step design annotation ------------------------------------
    lx = 1556
    steps = [
        (850, "01", "Pattern", "wettable stripes"),
        (928, "02", "Coalesce", "grow, then merge"),
        (1006, "03", "Collect", "gravity drains"),
    ]
    for y0, number, head, sub in steps:
        txt(c, number, lx, y0, 15.0, CORAL_DEEP, bold=True, tracking=1.4)
        txt(c, head, lx + 27, y0 + 2, 22.0, INK, bold=True)
        txt(c, sub, lx + 27, y0 + 25, 16.2, MUTED)
    # Fine vertical spine behind the three numbers.
    c.drawLine(lx + 4, 838, lx + 4, 1000, k.stroke("#D8B6A7", 1.2, 0.55))
    for yy in (850, 928, 1006):
        c.drawCircle(lx + 4, yy - 24, 2.6, k.fill(CORAL))

    # tiny in-panel caption below vial (kept very quiet)
    # (position leaves the bottom margin open for the figure footnote)


# ---------------------------------------------------------------------------
# Footer and assembly
# ---------------------------------------------------------------------------
def draw_footer(c):
    c.drawLine(80, 1130, 1720, 1130, k.stroke(INK, 1.05, 0.19, cap="butt"))
    note = ("Conceptual schematic, not to scale  ·  Classic wettability-contrast model after "
            "Parker & Lawrence, Nature 414, 33–34 (2001); simplified and still debated.")
    txt(c, note, 80, 1158, 18.4, MUTED, alpha=0.99)
    k.tracked_text(c, "SKIA-VECTOR   ·   FIGURE 02", 1720, 1158, sans(15.6, True),
                   k.fill(CORAL_DEEP, 0.83), 2.2, "right")


def draw(c):
    # Warm paper ground, with the faintest vertical light falloff.
    p = k.fill(PAPER)
    p.setShader(k.linear_gradient([(0, 0), (0, H)], [
        (0.0, "#FAF7F0"), (0.50, "#F7F3EB"), (1.0, "#F3EEE4"),
    ]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)

    draw_header(c)
    draw_scene_a(c)
    draw_panel_b(c)
    draw_panel_c(c)
    draw_footer(c)


def main():
    ap = argparse.ArgumentParser(description="Drinking the fog — a Nature-style vector schematic")
    ap.add_argument("--out", default=str(HERE / "out"), help="output directory")
    ap.add_argument("--basename", default="drinking-the-fog", help="output basename")
    ap.add_argument("--only", choices=["svg", "pdf", "png"], help="export only one format")
    ap.add_argument("--scale", type=float, default=1.0, help="PNG preview scale only")
    a = ap.parse_args()
    formats = dict(svg=True, pdf=True, png=True)
    if a.only:
        formats = {name: (name == a.only) for name in formats}
    paths = k.export_poster(
        draw, W, H, a.out, a.basename,
        title="Drinking the fog — a desert beetle's blueprint for water",
        author="skia-vector / JackWangSIA",
        subject="Nature-style conceptual schematic: bioinspired fog harvesting after the desert beetle",
        keywords="fog harvesting, desert beetle, Stenocara, biomimicry, wettability, schematic, vector",
        png_scale=a.scale, **formats,
    )
    for kind, p in paths.items():
        print(f"{kind:>3}  {p}  ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
