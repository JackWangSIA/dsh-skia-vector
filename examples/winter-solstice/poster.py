#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""冬至 · 长夜将尽，一阳来复 —— Python + Skia 原创矢量海报。

设计命题（反推提示词）：
    深青长夜里，金色日轮从层山后升起，湖面浮着碎金般的倒影，
    一叶小舟驶向光。现代东方气质，克制、雅致、有留白。
    用“长夜将尽，一阳来复”表达冬至不只是最长的夜，也是暖光回转的起点。

运行：
    python poster.py
    python poster.py --out out --scale 1
    python poster.py --only svg --out out

成品：SVG（文字转曲）、PDF（单页矢量）、PNG（预览）。
所有图形由同一份 draw(canvas) 绘制，不使用任何嵌入位图。
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path
import random
import sys

import skia

# 在 demo 目录与 skill 的 examples/ 目录都能直接运行。
HERE = Path(__file__).resolve().parent
for _p in (HERE, HERE.parent / "scripts", HERE.parent.parent / "scripts"):
    if (_p / "skia_kit.py").exists():
        sys.path.insert(0, str(_p))
        break
import skia_kit as k


# ---------------------------------------------------------------------------
# 构图与设计系统
# ---------------------------------------------------------------------------
W, H = 1200, 1600
CX, CY, R = 793, 650, 208
HORIZON = 1014

SERIF = k.find_font([
    "NotoSerifSC-VF.ttf", "NotoSerifSC-Regular.otf", "SourceHanSerifSC-Regular.otf",
    "NotoSerifCJKsc-Regular.otf", "Songti.ttc", "SimSun.ttf",
])
SANS = k.find_font([
    "bahnschrift.ttf", "Bahnschrift.ttf", "segoeui.ttf", "Arial.ttf",
    "Helvetica.ttc", "DejaVuSans.ttf",
])
NUMERALS = k.find_font([
    "georgia.ttf", "Georgia.ttf", "times.ttf", "Times New Roman.ttf", "DejaVuSerif.ttf",
])

IVORY = "#F4EAD8"
PALE_GOLD = "#EBCB92"
GOLD = "#D8B47B"
MUTED = "#A9C1B8"
VERMILION = "#C74E36"


def zf(size, weight=450):
    return k.font(SERIF, size, weight)


def sf(size, weight=450):
    return k.font(SANS, size, weight)


def nf(size):
    return k.font(NUMERALS, size)


# ---------------------------------------------------------------------------
# 背景、星野与星座
# ---------------------------------------------------------------------------
def draw_background(c):
    p = k.fill("#06141C")
    p.setShader(k.linear_gradient([(0, 0), (0, H)], [
        (0.00, "#020A12"), (0.23, "#061721"), (0.45, "#0B2932"),
        (0.62, "#0C2C34"), (0.80, "#061721"), (1.00, "#020A10"),
    ]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)

    # 极克制的青绿色天光，让左上不呆板。
    p = k.fill("#49B4A2")
    p.setShader(k.radial_gradient((180, 560), 610, [
        (0, "#2B9386", 0.105), (0.5, "#1D6D6B", 0.05), (1, "#1D6D6B", 0),
    ]))
    c.drawCircle(180, 560, 610, p)

    # 太阳背后由内而外的暖光。
    p = k.fill("#FFD28C")
    p.setShader(k.radial_gradient((CX, CY), 510, [
        (0, "#FFD794", 0.225), (0.36, "#F3B875", 0.115),
        (0.70, "#E5A269", 0.035), (1, "#E5A269", 0),
    ]))
    c.drawCircle(CX, CY, 510, p)


def draw_star_field(c):
    rng = random.Random(1221)
    for _ in range(230):
        x, y = rng.uniform(52, W - 52), rng.uniform(150, 770)
        if math.hypot(x - CX, y - CY) < R + 78:
            continue
        # 避开标题最密集的区域，不让细点干扰文字。
        if x < 590 and 165 < y < 440 and rng.random() < 0.82:
            continue
        depth = max(0.12, 1.0 - max(0.0, y - 560) / 280)
        radius = rng.uniform(0.45, 1.55) * (0.72 + 0.38 * depth)
        alpha = rng.uniform(0.12, 0.56) * depth
        c.drawCircle(x, y, radius, k.fill("#F8E9C6", alpha))

    # 少量四尖星芒，打破均匀散点的机械感。
    for x, y, r, alpha in [
        (636, 208, 6.0, 0.70), (1064, 392, 5.2, 0.66), (715, 302, 3.8, 0.52),
        (1080, 578, 3.6, 0.56), (175, 611, 4.2, 0.50), (348, 255, 3.2, 0.46),
        (920, 352, 3.4, 0.44), (572, 609, 3.6, 0.48),
    ]:
        c.drawCircle(x, y, r * 2.4, k.fill("#FFE1A6", alpha * 0.075))
        c.drawPath(k.spark_path(x, y, r, 0.10), k.fill("#FCE9BE", alpha))


def draw_big_dipper(c):
    """北斗七星：斗魁四星 + 斗柄三星；只做艺术化连星，不标星名。"""
    stars = [
        (876, 224), (931, 204), (988, 211), (1022, 250),
        (986, 295), (1042, 315), (1090, 277),
    ]
    links = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)]
    for a, b in links:
        c.drawLine(*stars[a], *stars[b], k.stroke("#E8C88F", 1.15, 0.36))
    radii = [3.5, 2.5, 2.7, 2.8, 3.3, 3.6, 3.0]
    for (x, y), r in zip(stars, radii):
        c.drawCircle(x, y, r * 3.6, k.fill("#FFDEA0", 0.075))
        c.drawCircle(x, y, r, k.fill("#FFECC7", 0.96))
        c.drawCircle(x, y, r * 0.42, k.fill("#FFFFFF", 0.66))

    # 星座名置于其下，像古星图旁的一行小注。
    k.tracked_text(c, "北斗 · 斗柄指子", 1088, 351, zf(15, 480),
                   k.fill(PALE_GOLD, 0.56), 2.2, "right")


# ---------------------------------------------------------------------------
# 日轨、刻度与日轮
# ---------------------------------------------------------------------------
def draw_orbits(c):
    # 两道倾斜天球轨迹，从标题下方掠过，暗示太阳的周年视运动。
    c.save()
    c.translate(CX, CY)
    c.rotate(-15)
    c.drawOval(skia.Rect.MakeLTRB(-528, -162, 528, 162), k.stroke(GOLD, 1.05, 0.19))
    c.drawOval(skia.Rect.MakeLTRB(-492, -143, 492, 143), k.stroke(GOLD, 0.85, 0.095))
    c.restore()

    # 同心环与六十等分刻度，像一架极简的太阳历仪。
    c.drawCircle(CX, CY, R + 34, k.stroke(PALE_GOLD, 1.35, 0.38))
    c.drawCircle(CX, CY, R + 62, k.stroke(PALE_GOLD, 0.95, 0.20))
    for i in range(60):
        a = math.radians(-90 + i * 6)
        major = i % 5 == 0
        r1 = R + 37
        r2 = R + (61 if major else 51)
        c.drawLine(CX + r1 * math.cos(a), CY + r1 * math.sin(a),
                   CX + r2 * math.cos(a), CY + r2 * math.sin(a),
                   k.stroke(PALE_GOLD, 1.3 if major else 0.95,
                            0.53 if major else 0.27, cap="butt"))

    # 四正方位的小标记；其中上方米字星指示“日南至”的至点。
    for angle, is_top in [(-90, True), (0, False), (180, False), (90, False)]:
        x = CX + (R + 77) * math.cos(math.radians(angle))
        y = CY + (R + 77) * math.sin(math.radians(angle))
        if is_top:
            c.drawPath(k.spark_path(x, y, 7.2, 0.13), k.fill("#FFE3AB", 0.92))
        else:
            c.drawCircle(x, y, 2.6, k.fill(PALE_GOLD, 0.68))

    # 日轮外的柔光与本体。
    p = k.fill("#FFD38B")
    p.setShader(k.radial_gradient((CX, CY), R + 170, [
        (0, "#FFE1A4", 0.19), (0.58, "#FFC677", 0.10), (1, "#FFC677", 0),
    ]))
    c.drawCircle(CX, CY, R + 170, p)

    disc = skia.Path()
    disc.addCircle(CX, CY, R)
    p = k.fill("#FFFFFF")
    p.setShader(k.linear_gradient([(CX, CY - R), (CX, CY + R)], [
        (0.00, "#FFEDB7"), (0.30, "#FBD18D"), (0.61, "#F3AC70"),
        (0.84, "#E38A5F"), (1.00, "#D77353"),
    ]))
    c.drawPath(disc, p)

    # 左上微暖高光，让平面圆盘有纸本套色的温润感。
    p = k.fill("#FFF0C2")
    p.setShader(k.radial_gradient((CX - 68, CY - 92), R * 1.12, [
        (0, "#FFF7DB", 0.38), (0.48, "#FFE5AD", 0.09), (1, "#FFE5AD", 0),
    ]))
    c.drawPath(disc, p)

    # 日轮内部的版刻式纹样：用同一暖色系的深色细线，不用黑。
    c.save()
    c.clipPath(disc, skia.ClipOp.kIntersect, True)
    eng = "#7D3D27"
    for rr, alpha in [(R - 68, 0.19), (R - 118, 0.15)]:
        c.drawCircle(CX, CY, rr, k.stroke(eng, 1.1, alpha))
    for i in range(72):
        a = math.radians(-90 + i * 5)
        major = i % 6 == 0
        r1 = R - 24
        r2 = r1 - (15 if major else 7)
        c.drawLine(CX + r1 * math.cos(a), CY + r1 * math.sin(a),
                   CX + r2 * math.cos(a), CY + r2 * math.sin(a),
                   k.stroke(eng, 1.35 if major else 1.0,
                            0.37 if major else 0.24, cap="butt"))
    # 圆心处一枚极小的“日中”记号。
    c.drawCircle(CX, CY, 10.5, k.fill("#FFE2A1", 0.20))
    c.drawCircle(CX, CY, 10.5, k.stroke(eng, 1.2, 0.24))
    for i in range(12):
        a = math.radians(i * 30)
        c.drawLine(CX + 18 * math.cos(a), CY + 18 * math.sin(a),
                   CX + 27 * math.cos(a), CY + 27 * math.sin(a),
                   k.stroke(eng, 1.25, 0.25))
    c.restore()
    c.drawCircle(CX, CY, R, k.stroke("#FFF1CA", 1.15, 0.31))


# ---------------------------------------------------------------------------
# 远山、层雾与湖水
# ---------------------------------------------------------------------------
FAR = [
    (-40, 884),
    (60, 868, 120, 806, 206, 800),
    (276, 795, 327, 762, 392, 761),
    (453, 760, 492, 806, 560, 822),
    (626, 838, 668, 811, 731, 812),
    (772, 813, 811, 822, 855, 822),
    (915, 822, 960, 801, 1019, 781),
    (1080, 760, 1119, 771, 1150, 797),
    (1188, 825, 1210, 845, 1240, 840),
]

MID = [
    (-40, 1000),
    (40, 975, 90, 910, 168, 882),
    (215, 864, 246, 918, 302, 935),
    (352, 949, 408, 888, 471, 859),
    (512, 840, 552, 916, 616, 925),
    (665, 933, 716, 916, 780, 924),
    (844, 932, 901, 900, 948, 877),
    (986, 858, 1015, 834, 1048, 829),
    (1092, 821, 1121, 874, 1172, 894),
    (1202, 906, 1216, 918, 1240, 913),
]

SHORE = [
    (-40, 1019),
    (50, 1014, 110, 1003, 172, 1001),
    (226, 998, 268, 1013, 326, 1012),
    (384, 1011, 430, 992, 492, 992),
    (556, 992, 602, 1015, 672, 1016),
    (742, 1017, 810, 1004, 872, 1007),
    (930, 1010, 982, 985, 1036, 987),
    (1090, 989, 1126, 1008, 1180, 1006),
    (1206, 1005, 1222, 1010, 1240, 1006),
]


def _ridge_path(anchors):
    path = skia.Path()
    path.moveTo(float(anchors[0][0]), float(anchors[0][1]))
    for seg in anchors[1:]:
        if len(seg) == 6:
            path.cubicTo(*[float(v) for v in seg])
        elif len(seg) == 4:
            path.quadTo(*[float(v) for v in seg])
        elif len(seg) == 2:
            path.lineTo(*[float(v) for v in seg])
        else:
            raise ValueError("ridge anchor 段长必须是 2 / 4 / 6")
    return path


def _closed(ridge, bottom=HORIZON + 5):
    p = skia.Path(ridge)
    p.lineTo(W + 40, bottom)
    p.lineTo(-40, bottom)
    p.close()
    return p


FAR_RIDGE, MID_RIDGE, SHORE_RIDGE = map(_ridge_path, (FAR, MID, SHORE))
FAR_CLOSED, MID_CLOSED, SHORE_CLOSED = map(_closed, (FAR_RIDGE, MID_RIDGE, SHORE_RIDGE))


def _draw_ridge(c, ridge, closed, stops, y_top, y_bottom,
                top_color=GOLD, top_alpha=0.30, top_width=1.35,
                contours=()):
    p = k.fill("#FFFFFF")
    p.setShader(k.linear_gradient([(0, y_top), (0, y_bottom)], stops))
    c.drawPath(closed, p)

    if contours:
        c.save()
        c.clipPath(closed, skia.ClipOp.kIntersect, True)
        for dy, alpha, line_width in contours:
            c.save()
            c.translate(0, dy)
            c.drawPath(ridge, k.stroke("#B9D5C8", line_width, alpha))
            c.restore()
        c.restore()

    if top_width > 0:
        c.drawPath(ridge, k.stroke(top_color, top_width, top_alpha))


def _mist(c, y0, y1, color, peak_alpha):
    y_mid = (y0 + y1) / 2
    p = k.fill(color)
    p.setShader(k.linear_gradient([(0, y0), (0, y1)], [
        (0.0, color, 0), (0.48, color, peak_alpha), (1.0, color, 0),
    ]))
    c.drawRect(skia.Rect.MakeLTRB(0, y0, W, y1), p)


def draw_mountains(c):
    # 远山：偏青灰，对比最弱，像被雾托住。
    _draw_ridge(
        c, FAR_RIDGE, FAR_CLOSED, [
            (0.00, "#3D6A6E"), (0.34, "#2C575D"),
            (0.70, "#1D444B"), (1.00, "#14343E"),
        ], 755, HORIZON + 4, top_alpha=0.33,
        contours=[(9, 0.075, 0.9), (21, 0.062, 0.9), (35, 0.050, 0.85),
                  (51, 0.040, 0.8), (70, 0.030, 0.8)],
    )
    _mist(c, 820, 1004, "#A4D0C5", 0.065)

    # 中景山：更暗、更重，山脊线用暖金勾出。
    _draw_ridge(
        c, MID_RIDGE, MID_CLOSED, [
            (0.00, "#153D47"), (0.28, "#102F3A"),
            (0.60, "#0A242E"), (1.00, "#061B25"),
        ], 823, HORIZON + 4, top_alpha=0.34, top_width=1.4,
        contours=[(8, 0.07, 0.9), (19, 0.055, 0.9), (32, 0.042, 0.85),
                  (48, 0.032, 0.8), (67, 0.025, 0.8)],
    )
    _mist(c, 887, 1044, "#7FB3B0", 0.075)

    # 近岸：低伏在水线之上，只留一线极细的亮边。
    _draw_ridge(
        c, SHORE_RIDGE, SHORE_CLOSED, [
            (0.00, "#0A2731"), (1.00, "#04141D"),
        ], 973, HORIZON + 4, top_color="#C7B98D", top_alpha=0.26, top_width=1.15,
        contours=[(4, 0.035, 0.8), (9, 0.025, 0.8)],
    )


def draw_water(c):
    rect = skia.Rect.MakeLTRB(0, HORIZON, W, H)
    p = k.fill("#071B25")
    p.setShader(k.linear_gradient([(0, HORIZON), (0, H)], [
        (0.00, "#163E47"), (0.10, "#102F39"), (0.25, "#0A222D"),
        (0.45, "#071923"), (0.70, "#041119"), (1.00, "#01070C"),
    ]))
    c.drawRect(rect, p)

    # 水面上太阳方向的远光。
    c.save()
    c.clipRect(rect, skia.ClipOp.kIntersect, True)
    p = k.fill("#FFD08A")
    p.setShader(k.radial_gradient((CX, HORIZON + 12), 390, [
        (0, "#FFD698", 0.14), (0.46, "#E8B273", 0.055), (1, "#E8B273", 0),
    ]))
    c.drawCircle(CX, HORIZON + 12, 390, p)
    c.restore()

    # 山影倒映：把中景山形以水线为轴翻折，透明度随水深渐淡。
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(0, HORIZON + 1, W, H), skia.ClipOp.kIntersect, True)
    c.save()
    c.translate(0, 2 * HORIZON)
    c.scale(1, -1)
    pr = k.fill("#020A10")
    pr.setShader(k.linear_gradient([(0, 840), (0, HORIZON)], [
        (0.0, "#020A10", 0), (0.45, "#020A10", 0.17), (0.82, "#020A10", 0.44),
        (1.0, "#020A10", 0.55),
    ]))
    c.drawPath(MID_CLOSED, pr)
    c.restore()
    c.restore()

    # 水天交界的一条微光。
    c.drawLine(0, HORIZON + 0.4, W, HORIZON + 0.4,
               k.stroke("#BCDDD0", 1.15, 0.28, cap="butt"))


def draw_ripples(c):
    rng = random.Random(2718)
    # 冷色碎波：大量短线、透明度低，不能比金字更抢眼。
    for _ in range(92):
        t = rng.random() ** 1.35
        y = HORIZON + 8 + t * 320
        length = (12 + rng.random() * 86) * (0.50 + 0.85 * (1 - 0.50 * t))
        x = rng.uniform(28, W - 28) - length * 0.5
        if abs(x + length / 2 - CX) < 100 * (1 - 0.55 * t):
            # 太阳光柱区域留给金色倒影，只夹杂极少量冷线。
            if rng.random() < 0.72:
                continue
        alpha = (0.09 + rng.random() * 0.14) * (1.10 - 0.45 * t)
        tint = rng.choice(["#8DBBB2", "#B6C7AF", "#6EA6A3"])
        c.drawLine(x, y, x + length, y, k.stroke(tint, 0.8 + rng.random() * 0.65, alpha))

    # 金色日影：从水线开始，一行行变窄、变长、变淡；部分被涟漪切开。
    # 先在光柱下垫一层渐隐的暖色薄晕，避免一排排金线显得生硬。
    wash = skia.Path()
    wash.moveTo(CX - 153, HORIZON + 5)
    wash.lineTo(CX + 153, HORIZON + 5)
    wash.lineTo(CX + 59, 1320)
    wash.lineTo(CX - 59, 1320)
    wash.close()
    pw = k.fill("#FFD28C")
    pw.setShader(k.linear_gradient([(0, HORIZON + 5), (0, 1320)], [
        (0.00, "#FFD896", 0.075), (0.45, "#F7BF78", 0.035), (1.00, "#F7BF78", 0),
    ]))
    c.drawPath(wash, pw)

    rng = random.Random(1221)
    y = HORIZON + 6.0
    end_y = 1320.0
    while y < end_y:
        t = (y - (HORIZON + 6.0)) / (end_y - (HORIZON + 6.0))
        envelope = (1.0 - t) ** 1.40
        half = (178.0 * envelope + 3.0) * (0.93 + 0.07 * math.sin(y * 0.091 + 0.6))
        cx = CX + math.sin(y * 0.071 + 0.4) * (3.0 + 18.0 * t) + rng.uniform(-2.6, 2.6)
        thick = 1.25 + 3.85 * (t ** 0.84) + rng.uniform(-0.22, 0.34)
        alpha = 0.53 * (1.0 - t) ** 0.90 + 0.035
        color = "#FFE3A5" if t < 0.22 else ("#F8C480" if t < 0.60 else "#EFB274")
        left, right = cx - half, cx + half

        pieces = [(left, right)]
        if t > 0.025 and rng.random() < 0.72:
            gap_center = cx + rng.uniform(-0.28, 0.28) * half
            gap_width = rng.uniform(3.0, 14.0) * (0.45 + t * 1.5)
            ga, gb = gap_center - gap_width / 2, gap_center + gap_width / 2
            if ga > left + 9 and gb < right - 9:
                pieces = [(left, ga), (gb, right)]
                if rng.random() < 0.32 and gb - ga > 7:
                    mid = (ga + gb) / 2
                    pieces.insert(1, (mid - 1.7, mid + 1.7))
        for a, b in pieces:
            if b - a > 2.0:
                c.drawRoundRect(
                    skia.Rect.MakeLTRB(a, y - thick / 2, b, y + thick / 2),
                    thick / 2, thick / 2, k.fill(color, alpha),
                )
        y += 5.6 + 6.1 * t + rng.uniform(-0.58, 1.25)

    # 光柱边缘的零碎亮点。
    rng = random.Random(3141)
    for _ in range(26):
        t = rng.uniform(0.05, 0.95)
        y = HORIZON + 12 + t * 285
        w = (16 + rng.random() * 26) * (1.0 - 0.60 * t)
        x = CX + rng.choice([-1, 1]) * rng.uniform(45, 205) * (1.05 - 0.50 * t)
        c.drawLine(x - w / 2, y, x + w / 2, y,
                   k.stroke("#F2C48B", 1.0 + 0.6 * rng.random(),
                            0.15 * (1 - 0.55 * t)))

    # 水面两点小星芒，是倒影的“眼”。
    for x, y, r, alpha in [(CX + 46, HORIZON + 46, 4.6, 0.66),
                           (CX - 28, HORIZON + 83, 3.2, 0.44)]:
        c.drawPath(k.spark_path(x, y, r, 0.11), k.fill("#FFEAC2", alpha))


# ---------------------------------------------------------------------------
# 一叶渡舟与归鸟
# ---------------------------------------------------------------------------
def draw_boat(c):
    """一叶扁舟：剪影极小，面对初阳，是画面里的叙事标点。"""
    c.save()
    c.translate(556, 1098)

    # 舟影与尾迹。
    c.drawOval(skia.Rect.MakeLTRB(-67, -2, 74, 8),
               k.fill("#01090F", 0.55))
    for x1, x2, yy, alpha, width in [
        (-56, -122, 1.5, 0.25, 1.25), (-70, -162, 6.5, 0.16, 1.0),
        (-32, -75, -3.0, 0.20, 1.05),
    ]:
        c.drawLine(x1, yy, x2, yy, k.stroke("#B3CEC5", width, alpha))

    # 船身。
    hull = skia.Path()
    hull.moveTo(-62, -14)
    hull.quadTo(-47, 1, -25, 4)
    hull.quadTo(15, 10, 66, -18)
    hull.lineTo(57, -13)
    hull.quadTo(14, 2, -25, -3)
    hull.quadTo(-45, -8, -62, -14)
    hull.close()
    c.drawPath(hull, k.fill("#020D15"))
    top = skia.Path()
    top.moveTo(-61, -13.3)
    top.quadTo(-43, -7, -25, -3)
    top.quadTo(14, 2, 56, -12.7)
    c.drawPath(top, k.stroke("#DBC08D", 1.1, 0.68))

    # 船夫：蓑衣与斗笠，只保留剪影可辨的几笔。
    body = skia.Path()
    body.moveTo(-30, -8)
    body.quadTo(-28, -19, -22, -24)
    body.quadTo(-16, -20, -12, -8)
    body.close()
    c.drawPath(body, k.fill("#020D15"))
    c.drawCircle(-19, -26, 3.0, k.fill("#020D15"))
    hat = skia.Path()
    hat.moveTo(-34, -24)
    hat.quadTo(-20, -31, -16, -36)
    hat.quadTo(-11, -30, -4, -24)
    hat.quadTo(-18, -27, -34, -24)
    hat.close()
    c.drawPath(hat, k.fill("#020D15"))

    # 一柄长篙入水；局部暖金让它不在深色中消失。
    c.drawLine(-9, -19, 38, -4, k.stroke("#020D15", 2.1, 1.0))
    c.drawLine(38, -4, 56, 8, k.stroke("#020D15", 1.6, 0.90))
    c.drawLine(30, -7, 48, -1, k.stroke("#BEA878", 0.85, 0.34))

    # 船头一盏小灯：全画最小的暖光焦点。
    c.drawCircle(31, -24, 13, k.fill("#FFC56B", 0.09))
    c.drawLine(29, -12, 31, -28, k.stroke("#020D15", 1.3, 1.0))
    c.drawOval(skia.Rect.MakeLTRB(27.9, -27.5, 34.1, -19.5), k.fill("#FFD182", 0.96))
    c.drawCircle(31, -24.0, 1.7, k.fill("#FFF3CC", 0.95))
    # 灯在水里的倒影：三条逐渐变淡的金线。
    for yy, ww, alpha in [(1.2, 5.0, 0.50), (5.2, 7.0, 0.30), (9.0, 4.5, 0.18)]:
        c.drawLine(31 - ww / 2, yy, 31 + ww / 2, yy,
                   k.stroke("#FBD08B", 1.05, alpha))
    c.restore()


def draw_birds(c):
    # 一队归鸟自左下向太阳飞去；它们与渡舟构成方向上的呼应。
    for x, y, s, alpha in [
        (442, 606, 9.0, 0.50), (483, 579, 7.2, 0.46), (512, 599, 6.0, 0.41),
        (540, 562, 5.2, 0.36), (566, 583, 4.4, 0.32),
    ]:
        p = skia.Path()
        p.moveTo(x - s, y - s * 0.27)
        p.quadTo(x - s * 0.55, y - s * 0.48, x, y + s * 0.15)
        p.quadTo(x + s * 0.40, y - s * 0.54, x + s, y - s * 0.44)
        c.drawPath(p, k.stroke("#D8C9A8", 1.25 + s * 0.035, alpha))


def draw_paper_grain(c):
    """纸本微粒：全部是矢量小圆，近看有细颗粒，远看只是一层很轻的空气感。

    放在所有景物之后、文字之前，避免影响字形清晰；不使用任何位图噪声。
    """
    rng = random.Random(2412)
    for i in range(1150):
        x = rng.uniform(42, W - 42)
        y = rng.uniform(42, H - 42)
        r = rng.uniform(0.30, 0.90)
        if i % 4 == 0:
            c.drawCircle(x, y, r, k.fill("#031018", rng.uniform(0.018, 0.048)))
        else:
            c.drawCircle(x, y, r, k.fill("#F8E6C5", rng.uniform(0.018, 0.050)))


# ---------------------------------------------------------------------------
# 版框与全部排版
# ---------------------------------------------------------------------------
def draw_frame(c):
    inset = 32
    c.drawRect(skia.Rect.MakeLTRB(inset, inset, W - inset, H - inset),
               k.stroke(GOLD, 0.9, 0.16, cap="butt", join="miter"))
    # 四角短括号，给版面一点档案纸的秩序感。
    arm = 24
    for sx, sy in [(1, 1), (-1, 1), (1, -1), (-1, -1)]:
        x = inset if sx == 1 else W - inset
        y = inset if sy == 1 else H - inset
        p = skia.Path()
        p.moveTo(x + sx * arm, y)
        p.lineTo(x, y)
        p.lineTo(x, y + sy * arm)
        c.drawPath(p, k.stroke(PALE_GOLD, 1.35, 0.60, cap="butt", join="miter"))


def draw_seal(c):
    """朱文节气印：两行四字，自上而下、自左至右读作“一阳来复”。"""
    cx, cy, side = 654, 270, 92
    c.save()
    c.rotate(-3.2, cx, cy)
    box = skia.Rect.MakeLTRB(cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2)
    p = k.fill("#C74E36")
    p.setShader(k.linear_gradient(
        [(cx - side / 2, cy - side / 2), (cx + side / 2, cy + side / 2)],
        [(0.0, "#D56145"), (0.55, "#C64C34"), (1.0, "#AC3829")],
    ))
    c.drawRoundRect(box, 3.2, 3.2, p)
    inner = skia.Rect.MakeLTRB(box.left() + 5.2, box.top() + 5.2,
                              box.right() - 5.2, box.bottom() - 5.2)
    c.drawRoundRect(inner, 1.4, 1.4, k.stroke("#FCE7C0", 1.15, 0.76))

    sf_font = zf(32, 720)
    off = 21.0
    glyphs = [
        ("一", cx - off, cy - off), ("阳", cx + off, cy - off),
        ("来", cx - off, cy + off), ("复", cx + off, cy + off),
    ]
    for ch, gx, gy in glyphs:
        k.draw_text(c, ch, gx, gy + 11.4, sf_font, k.fill("#FFF1D5", 0.97), "center")
    c.restore()


def draw_typography(c):
    # ---- 页眉 ------------------------------------------------------------
    k.draw_text(c, "二十四节气", 84, 95, zf(19, 560), k.fill(IVORY, 0.94))
    c.drawLine(195, 80, 195, 99, k.stroke(PALE_GOLD, 1.0, 0.40, cap="butt"))
    k.tracked_text(c, "SOLAR TERMS   /   FIELD NOTE 022", 211, 94.7,
                   sf(15.2, 450), k.fill(GOLD, 0.90), 3.25)
    k.tracked_text(c, "冬节  ·  No. 22 / 24", 1116, 94.7,
                   zf(16.5, 510), k.fill(GOLD, 0.86), 2.2, "right")
    c.drawLine(84, 132, 1116, 132, k.stroke(GOLD, 0.95, 0.28, cap="butt"))
    c.drawLine(84, 132, 185, 132, k.stroke(PALE_GOLD, 1.4, 0.62, cap="butt"))

    # ---- 主标题 ----------------------------------------------------------
    tp = k.fill("#FFF7E4")
    tp.setShader(k.linear_gradient([(0, 174), (0, 396)], [
        (0.0, "#FFF9EB"), (0.48, "#F6E7CB"), (1.0, "#E6C68D"),
    ]))
    k.tracked_text(c, "冬至", 83, 390, zf(250, 680), tp, 4.0)
    draw_seal(c)

    k.tracked_text(c, "THE WINTER SOLSTICE", 89, 468, sf(21.5, 500),
                   k.fill(PALE_GOLD, 0.95), 5.3)
    k.tracked_text(c, "斗指子  ·  日南至  ·  一阳生", 89, 505,
                   zf(18.0, 500), k.fill("#CED2BF", 0.82), 2.75)

    # 标题下第一行小注，留住左侧呼吸感。
    c.drawLine(89, 554, 126, 554, k.stroke(PALE_GOLD, 1.1, 0.58, cap="butt"))
    k.tracked_text(c, "日南至，景最长；阴极之至，阳气始生。", 89, 589,
                   zf(17.0, 430), k.fill("#B9CCC3", 0.83), 1.25)

    # ---- 右侧竖排题记 ----------------------------------------------------
    c.drawPath(k.spark_path(1116, 385, 4.2, 0.12), k.fill(PALE_GOLD, 0.63))
    k.vertical_text(c, "夜至此而极　昼自此而生", 1116, 404,
                    zf(24, 460), k.fill("#D6C7A7", 0.86), step=32.4)

    # ---- 页脚 ------------------------------------------------------------
    c.drawLine(84, 1298, 1116, 1298, k.stroke(GOLD, 0.95, 0.30, cap="butt"))
    c.drawLine(84, 1298, 181, 1298, k.stroke(PALE_GOLD, 1.45, 0.62, cap="butt"))

    k.tracked_text(c, "AFTER THE LONGEST NIGHT", 88, 1336, sf(16.0, 480),
                   k.fill(PALE_GOLD, 0.90), 4.0)
    phrase = k.fill("#F5E9CF")
    phrase.setShader(k.linear_gradient([(0, 1356), (0, 1410)], [
        (0.0, "#FFF8E5"), (0.55, "#F1DCB7"), (1.0, "#DCB777"),
    ]))
    k.tracked_text(c, "长夜将尽　一阳来复", 86, 1406, zf(62, 560), phrase, 3.0)

    body_paint = k.fill("#ABC2B8", 0.92)
    k.draw_text(c, "北半球白昼最短之日，", 89, 1461, zf(23.0, 410), body_paint)
    k.draw_text(c, "也是光亮悄然回转之时。", 89, 1495, zf(23.0, 410), body_paint)

    # 右侧：太阳黄经 270° + 二十四刻度小历盘
    k.tracked_text(c, "太阳行至", 1116, 1335, zf(17.0, 520),
                   k.fill(PALE_GOLD, 0.88), 4.2, "right")

    dial_cx, dial_cy, dial_r = 821.0, 1378.0, 34.0
    c.drawCircle(dial_cx, dial_cy, dial_r, k.stroke(GOLD, 1.1, 0.43))
    c.drawCircle(dial_cx, dial_cy, dial_r - 9, k.stroke(GOLD, 0.9, 0.18))
    for i in range(24):
        a = math.radians(-90 + i * 15)
        is_highlight = i == 21  # 第二十二个节气，落在黄经 270°
        if is_highlight:
            c.drawCircle(dial_cx + (dial_r - 16) * math.cos(a),
                         dial_cy + (dial_r - 16) * math.sin(a), 3.2,
                         k.fill("#EB8A63", 0.98))
            c.drawLine(dial_cx + dial_r * math.cos(a), dial_cy + dial_r * math.sin(a),
                       dial_cx + (dial_r + 9) * math.cos(a),
                       dial_cy + (dial_r + 9) * math.sin(a),
                       k.stroke("#EB8A63", 1.5, 0.88))
        else:
            c.drawLine(dial_cx + (dial_r + 1) * math.cos(a),
                       dial_cy + (dial_r + 1) * math.sin(a),
                       dial_cx + (dial_r + (7 if i % 6 == 0 else 4)) * math.cos(a),
                       dial_cy + (dial_r + (7 if i % 6 == 0 else 4)) * math.sin(a),
                       k.stroke(GOLD, 1.0, 0.45 if i % 6 == 0 else 0.28, cap="butt"))
    # 圆心的日轮缩记
    c.drawCircle(dial_cx, dial_cy, 4.2, k.fill(PALE_GOLD, 0.74))
    for i in range(8):
        a = math.radians(i * 45)
        c.drawLine(dial_cx + 9.0 * math.cos(a), dial_cy + 9.0 * math.sin(a),
                   dial_cx + 14.0 * math.cos(a), dial_cy + 14.0 * math.sin(a),
                   k.stroke(PALE_GOLD, 1.0, 0.5))

    num_paint = k.fill("#F3DCA9")
    num_paint.setShader(k.linear_gradient([(0, 1344), (0, 1420)], [
        (0.0, "#FFF0CD"), (0.55, "#EBCF98"), (1.0, "#D6AB6B"),
    ]))
    w_num = k.draw_text(c, "270°", 1116, 1420, nf(108), num_paint, "right")

    k.tracked_text(c, "太阳黄经  ·  SOLAR LONGITUDE", 1116, 1460, zf(16.2, 480),
                   k.fill("#BECAB9", 0.84), 2.05, "right")
    k.tracked_text(c, "直射南回归线  ·  日影最长", 1116, 1494, zf(17.4, 450),
                   k.fill("#AFC5B9", 0.78), 1.65, "right")

    # ---- 最底部版权 / 档案行 ---------------------------------------------
    c.drawLine(84, 1517, 1116, 1517, k.stroke(GOLD, 0.85, 0.25, cap="butt"))
    k.tracked_text(c, "二十四节气　·　第二十二　·　冬节", 84, 1543,
                   zf(15.6, 500), k.fill("#C9B78F", 0.78), 2.0)
    k.tracked_text(c, "SKIA VECTOR STUDY  ·  2026", 1116, 1542.5,
                   sf(14.2, 430), k.fill("#C4B592", 0.66), 3.0, "right")


# ---------------------------------------------------------------------------
# 总装与导出
# ---------------------------------------------------------------------------
def draw(c):
    draw_background(c)
    draw_star_field(c)
    draw_big_dipper(c)
    draw_orbits(c)
    draw_mountains(c)
    draw_water(c)
    draw_ripples(c)
    draw_boat(c)
    draw_birds(c)
    draw_paper_grain(c)
    draw_frame(c)
    draw_typography(c)


def main():
    ap = argparse.ArgumentParser(description="冬至 · Skia 原创矢量海报")
    ap.add_argument("--out", default=str(HERE / "out"), help="输出目录")
    ap.add_argument("--basename", default="winter-solstice", help="输出文件基名")
    ap.add_argument("--only", choices=["svg", "pdf", "png"], help="只导出一种格式")
    ap.add_argument("--scale", type=float, default=1.0, help="PNG 预览缩放倍数")
    a = ap.parse_args()
    formats = dict(svg=True, pdf=True, png=True)
    if a.only:
        formats = {k_: (k_ == a.only) for k_ in formats}
    paths = k.export_poster(
        draw, W, H, a.out, a.basename,
        title="冬至 — 长夜将尽，一阳来复",
        author="skia-vector demo",
        subject="二十四节气 · 冬至 · Python + Skia 原创矢量海报",
        keywords="冬至, 二十四节气, 矢量图, Skia, poster",
        png_scale=a.scale, **formats,
    )
    for kind, p in paths.items():
        print(f"{kind:>3}  {p}  ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
