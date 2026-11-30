"""Draw the GHS05 corrosion symbol (the industry's "corrosive" mark) as clean outlines.

    python3 draw_corrosive_symbol.py <out.json> [--check <official image> <comparison.png>]

Two test tubes: one drips onto a metal bar, the other onto a hand, and both are being eaten away.
It is redrawn, not traced: the only official copy to hand (Health Canada's, 186 x 173 px, kept
with Carbon and Capital's chemical cans) is too small to trace cleanly. Positions and line
widths were read off that copy at 16x, so the numbers below are in 1/16ths of its pixels,
counted from (36, 50). --check draws the result back over that copy and reports the match.

Writes layers of 'ink' outlines in units of the hazard diamond's height (x centred, y up from
the diamond's middle). The symbol is centred and sized to fill the diamond. The diamond itself
is drawn by rb_corrosive_mark().
"""
import argparse, json, math
import numpy as np
from PIL import Image, ImageDraw

WEIGHT = 1.13                   # strokes a little heavier than read off: matches the copy's ink area
FILL = 0.385                    # how close the symbol comes to the diamond's edge (its tips are at 0.5)

# Filled shapes: the liquid in each tube, and the metal bar with the bite taken out of it.
SHAPES = [
    [(468, 246), (640, 232), (780, 221), (852, 214), (848, 244), (760, 251), (620, 275), (530, 293), (482, 313), (468, 300)],
    [(996, 222), (1060, 211), (1120, 211), (1280, 228), (1430, 240), (1450, 250), (1442, 312), (1400, 301), (1280, 273), (1130, 254), (1060, 243), (1000, 228)],
    [(65, 652), (362, 652), (385, 671), (418, 686), (445, 689), (474, 686), (510, 671), (540, 652), (803, 652), (803, 788), (65, 788)],
]
# Round-ended strokes: (width, points), or points that carry their own width as a third number.
STROKES = [
    # left tube: outline, mouth, the drip leaving it and the falling drop
    (30, [(446, 186), (540, 170), (640, 153), (730, 136), (800, 124), (850, 120), (890, 138), (905, 176), (889, 211), (846, 229), (780, 237)]),
    (32, [(446, 186), (457, 240), (468, 300)]),
    (0, [(466, 300, 26), (464, 345, 40), (461, 385, 58), (459, 404, 54)]),
    (0, [(452, 486, 40), (448, 520, 58), (446, 546, 62)]),
    # right tube
    (30, [(1456, 180), (1370, 166), (1280, 150), (1190, 133), (1100, 117), (1032, 109), (984, 124), (963, 165), (981, 205), (1030, 227), (1082, 235)]),
    (28, [(1456, 180), (1448, 235), (1438, 300)]),
    (0, [(1438, 295, 26), (1438, 335, 46), (1438, 362, 60), (1438, 374, 56)]),
    (0, [(1438, 446, 44), (1438, 480, 62), (1438, 508, 64)]),
    # fumes off the metal
    (30, [(276, 455), (298, 500), (298, 535), (328, 562), (348, 600), (376, 646)]),
    (28, [(356, 500), (353, 538), (377, 572), (386, 608), (394, 642)]),
    (28, [(528, 482), (538, 516), (512, 552), (502, 590), (490, 630)]),
    (30, [(604, 455), (582, 500), (578, 540), (550, 576), (530, 612), (500, 634)]),
    # fumes off the hand
    (28, [(1236, 350), (1258, 390), (1264, 434), (1292, 468), (1316, 512)]),
    (26, [(1318, 358), (1310, 394), (1338, 430), (1346, 468), (1364, 500)]),
    (28, [(1530, 335), (1546, 370), (1522, 410), (1514, 450), (1496, 488)]),
    (26, [(1636, 312), (1610, 352), (1606, 402), (1574, 436), (1564, 474), (1546, 508)]),
    # hand: its top with the bite out of it, the first finger, the fingertips, the little finger and wrist, the thumb
    (28, [(1636, 622), (1590, 622), (1545, 606), (1502, 580), (1466, 567), (1438, 588), (1408, 593), (1370, 578), (1330, 557), (1290, 567), (1248, 573)]),
    (24, [(1248, 573), (1251, 600), (1244, 622)]),
    (26, [(1426, 602), (1382, 622), (1300, 627), (1240, 625), (1186, 623), (1150, 648)]),
    (24, [(1308, 666), (1230, 665), (1160, 665), (1117, 674), (1100, 698), (1114, 722), (1160, 727), (1230, 724), (1308, 723)]),
    (24, [(1148, 728), (1168, 757), (1198, 772), (1260, 774), (1342, 773)]),
    (28, [(1198, 774), (1215, 804), (1244, 823), (1330, 827), (1424, 831), (1490, 826), (1545, 809), (1590, 787), (1636, 785)]),
    (24, [(1384, 628), (1402, 667), (1438, 695), (1476, 709)]),
]


def smooth(points, per=8):
    """A Catmull-Rom curve through the points (positions and widths alike)."""
    P = np.array(points, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for t in np.arange(per) / per:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-2]])


def stroke(width, points):
    """A stroke with round ends as one closed outline."""
    pts = smooth([(*p, width) if len(p) == 2 else p for p in points]); xy, r = pts[:, :2], pts[:, 2] / 2 * WEIGHT
    d = np.gradient(xy, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.c_[-d[:, 1], d[:, 0]]

    def cap(centre, radius, start):
        return [centre + radius * np.array([math.cos(start - math.pi * k / 9), math.sin(start - math.pi * k / 9)]) for k in range(1, 9)]
    end = cap(xy[-1], r[-1], math.atan2(n[-1][1], n[-1][0])); begin = cap(xy[0], r[0], math.atan2(-n[0][1], -n[0][0]))
    return np.array(list(xy + n * r[:, None]) + end + list((xy - n * r[:, None])[::-1]) + begin)


ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--check', nargs=2)
a = ap.parse_args()
outlines = [np.array(s, float) for s in SHAPES] + [stroke(w, p) for w, p in STROKES]
everything = np.vstack(outlines); middle_x = (everything[:, 0].min() + everything[:, 0].max()) / 2
reach = lambda y: (np.abs(everything[:, 0] - middle_x) + np.abs(everything[:, 1] - y)).max()
middle_y = min(np.linspace(everything[:, 1].min(), everything[:, 1].max(), 400), key=reach)      # the height at which it fits largest
k = FILL / reach(middle_y)
layers = [{'fill': 'ink', 'outline': [[round(float((x - middle_x) * k), 5), round(float((middle_y - y) * k), 5)] for x, y in o]} for o in outlines]
json.dump({'symbol': 'GHS05 corrosion', 'source': "redrawn from Health Canada's official artwork", 'layers': layers}, open(a.out, 'w'))
print('outlines', len(layers), '| height as a share of the diamond', round(float(np.ptp(everything[:, 1]) * k), 3), 'width', round(float(np.ptp(everything[:, 0]) * k), 3))

if a.check:
    official = Image.open(a.check[0]).convert('RGB'); up = 8
    mine = Image.new('L', (official.width * up, official.height * up), 255); d = ImageDraw.Draw(mine)
    for o in outlines:
        d.polygon([((36 + x / 16) * up, (50 + y / 16) * up) for x, y in o], fill=0)
    box = (36, 50, 142, 104)
    ours = np.asarray(mine.resize(official.size, Image.BOX).crop(box)).astype(float)
    rgb = np.asarray(official.crop(box)).astype(float); theirs = rgb.max(-1)                      # the red border counts as light
    x, y = ours < 128, theirs < 128
    print('match with the official copy: overlap %.2f (shared / combined area), ink area %.2f of theirs, correlation %.3f' % ((x & y).sum() / (x | y).sum(), x.sum() / y.sum(), np.corrcoef(ours.ravel(), theirs.ravel())[0, 1]))
    size = ((box[2] - box[0]) * 8, (box[3] - box[1]) * 8)
    top = official.crop(box).resize(size, Image.LANCZOS); low = mine.crop(tuple(v * up for v in box)).convert('RGB').resize(size, Image.LANCZOS)
    sheet = Image.new('RGB', (size[0] * 2 + 10, size[1]), (128, 128, 128)); sheet.paste(top, (0, 0)); sheet.paste(low, (size[0] + 10, 0)); sheet.save(a.check[1])
