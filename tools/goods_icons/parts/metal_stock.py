# Metal stock, and what every alloy icon shares: lit grey metal in flat tones, a rainbow sheen in
# flat bands, and one gold purpose symbol over its bottom right corner. Every symbol fits the same
# square slot, one sixth of the composition area (the canvas inside its margins, drawn on or not);
# the metal's rectangle is about 80% of it (owner, 2026-11-30). After the approved 2D alloy icons. Light is fixed at the upper left, so tops and ends that face the camera are lit and
# the long right-hand sides are not: cream highlights go only on lit faces.

# The sheen, from its outer edge to its middle, like the heat colours on real metal. The last colour fills the middle.
RB_SHEEN = ((196, 166, 98), (176, 108, 112), (112, 146, 138), (74, 108, 158), (104, 84, 128))
RB_SHEEN_STEPS = 3                      # flat steps from each colour to the next: the owner chose the finer bands (2026-11-30)
RB_SHEEN_STRENGTH = 0.58                # how far each band goes from the metal's tone to its colour

# Purpose symbols, traced from the 2D icons in their own pixels (x right, y down). Every shape is a
# list of curves that meet at corners: the outline, then lists of shaded, ink and highlight shapes.
RB_SYMBOL_SLOT = 1 / 6                  # the slot's share of the composition area: 176 px square on the 512 canvas, borders included
RB_SYMBOL_BORDER_PX = 2.75              # its ink border on the 512 canvas: over the metal it would otherwise get only the thin line
RB_SYMBOLS = {
    'feather': {
        'outline': [
            [(1838, 118), (1866, 180), (1878, 236), (1874, 294), (1858, 345), (1840, 388)],
            [(1840, 388), (1826, 430), (1800, 468), (1768, 503), (1730, 534)],
            [(1730, 534), (1708, 572), (1672, 606), (1632, 622), (1594, 630)],
            [(1594, 630), (1552, 654), (1492, 664), (1448, 658), (1420, 660), (1400, 684), (1376, 716), (1356, 744), (1338, 752), (1320, 742), (1318, 726), (1336, 700), (1362, 664), (1388, 628), (1397, 606), (1397, 566), (1406, 514), (1424, 466), (1442, 436)],
            [(1442, 436), (1452, 404), (1474, 366), (1506, 332), (1540, 306)],
            [(1540, 306), (1552, 272), (1580, 232), (1624, 196), (1688, 167), (1758, 152), (1810, 140), (1838, 118)],
        ],
        'shade': [
            [[(1878, 236), (1874, 294)], [(1874, 294), (1840, 388)], [(1840, 388), (1800, 468)], [(1800, 468), (1730, 534)], [(1730, 534), (1672, 606)], [(1672, 606), (1594, 630)], [(1594, 630), (1492, 664)], [(1492, 664), (1420, 660)], [(1420, 660), (1500, 610)], [(1500, 610), (1600, 548)], [(1600, 548), (1690, 462)], [(1690, 462), (1770, 372)], [(1770, 372), (1832, 290)], [(1832, 290), (1878, 236)]],
        ],
        'ink': [
            [[(1792, 238), (1752, 292), (1680, 386), (1600, 472), (1500, 562), (1412, 642), (1476, 560), (1576, 456), (1656, 366), (1742, 280), (1792, 238)]],
            [[(1712, 395), (1775, 392), (1844, 377)], [(1836, 403), (1774, 405), (1712, 395)]],
            [[(1598, 518), (1664, 520), (1735, 527)], [(1724, 547), (1658, 536), (1598, 518)]],
            [[(1511, 600), (1552, 605), (1601, 623)], [(1588, 638), (1544, 621), (1511, 600)]],
            [[(1478, 513), (1458, 478), (1445, 429)], [(1430, 452), (1447, 489), (1478, 513)]],
            [[(1566, 413), (1556, 360), (1550, 293)], [(1532, 311), (1537, 360), (1566, 413)]],
        ],
        'glint': [
            [[(1590, 346), (1608, 286), (1650, 236), (1708, 206), (1778, 196)], [(1778, 196), (1722, 218), (1674, 250), (1632, 296), (1590, 346)]],
        ],
    },
    'arm': {
        'outline': [
            [(1668, 174), (1706, 190), (1760, 222), (1816, 260)],
            [(1816, 260), (1821, 304), (1826, 350)],
            [(1826, 350), (1810, 362), (1772, 372)],
            [(1772, 372), (1774, 396), (1756, 414), (1714, 420), (1676, 434), (1640, 426), (1606, 424)],
            [(1606, 424), (1595, 480), (1592, 545), (1600, 606)],
            [(1600, 606), (1646, 588), (1700, 580), (1752, 582), (1802, 600), (1846, 632), (1868, 664)],
            [(1868, 664), (1868, 820)],
            [(1868, 820), (1786, 820)],
            [(1786, 820), (1740, 840), (1680, 856), (1610, 860), (1530, 849), (1456, 824), (1392, 786)],
            [(1392, 786), (1384, 704), (1388, 622), (1403, 540), (1429, 464), (1464, 394), (1508, 320), (1554, 260), (1604, 212), (1668, 174)],
        ],
        'shade': [
            [[(1868, 690), (1868, 820)], [(1868, 820), (1786, 820)], [(1786, 820), (1740, 840), (1680, 856), (1610, 860), (1530, 849), (1456, 824), (1404, 792)], [(1404, 792), (1500, 806), (1610, 806), (1710, 786), (1796, 748), (1868, 690)]],
            [[(1606, 424), (1595, 480), (1592, 545), (1600, 606)], [(1600, 606), (1572, 640)], [(1572, 640), (1558, 560), (1562, 480), (1582, 408)], [(1582, 408), (1606, 424)]],
        ],
        'ink': [
            [[(1618, 336), (1642, 324)], [(1642, 324), (1650, 338), (1690, 354), (1712, 360), (1740, 352), (1764, 360), (1786, 354), (1808, 360), (1830, 350)], [(1830, 350), (1806, 366), (1774, 374), (1736, 374), (1694, 386), (1618, 336)]],
            [[(1648, 256), (1652, 296), (1644, 334)], [(1628, 336), (1640, 298), (1648, 256)]],
            [[(1706, 242), (1714, 292), (1705, 354)], [(1690, 352), (1704, 296), (1706, 242)]],
            [[(1756, 268), (1761, 312), (1753, 356)], [(1742, 354), (1752, 312), (1756, 268)]],
            [[(1796, 290), (1803, 326), (1803, 360)], [(1792, 358), (1795, 326), (1796, 290)]],
            [[(1572, 384), (1592, 400), (1622, 412)], [(1608, 434), (1598, 418), (1572, 384)]],
            [[(1512, 724), (1534, 676), (1566, 634), (1594, 602)], [(1603, 608), (1574, 648), (1540, 690), (1512, 724)]],
        ],
        'glint': [
            [[(1690, 196), (1748, 222), (1812, 264)], [(1812, 264), (1812, 282)], [(1812, 282), (1752, 240), (1690, 196)]],
            [[(1523, 468), (1488, 522), (1454, 592), (1430, 664), (1418, 738)], [(1418, 738), (1458, 738)], [(1458, 738), (1468, 664), (1490, 570), (1523, 468)]],
            [[(1556, 742), (1586, 692), (1632, 642), (1692, 614), (1752, 614), (1814, 660)], [(1814, 660), (1750, 648), (1694, 652), (1626, 688), (1556, 742)]],
        ],
    },
    'bolt': {
        'round': True,                  # its border gets round corners: a plain one goes thin at such sharp points
        'outline': [
            [(1648, 147), (1845, 147)],
            [(1845, 147), (1710, 373)],
            [(1710, 373), (1858, 375)],
            [(1858, 375), (1508, 793)],
            [(1508, 793), (1642, 470)],
            [(1642, 470), (1505, 480)],
            [(1505, 480), (1648, 147)],
        ],
        'shade': [
            [[(1800, 147), (1845, 147)], [(1845, 147), (1710, 373)], [(1710, 373), (1668, 373)], [(1668, 373), (1800, 147)]],
            [[(1800, 374), (1858, 375)], [(1858, 375), (1508, 793)], [(1508, 793), (1544, 706)], [(1544, 706), (1800, 374)]],
        ],
        'ink': [
        ],
        'glint': [
            [[(1660, 160), (1790, 162)], [(1790, 162), (1703, 185)], [(1703, 185), (1524, 462)], [(1524, 462), (1520, 458)], [(1520, 458), (1660, 160)]],
        ],
    },
    'magnet': {
        'outline': [
            [(1387, 650), (1500, 478)],
            [(1500, 478), (1545, 415), (1605, 370), (1680, 352), (1758, 368), (1820, 418), (1860, 488), (1868, 560), (1850, 632), (1820, 680)],
            [(1820, 680), (1697, 852)],
            [(1697, 852), (1612, 790)],
            [(1612, 790), (1733, 617)],
            [(1733, 617), (1750, 575), (1745, 530), (1716, 496), (1674, 484), (1628, 497), (1590, 537)],
            [(1590, 537), (1475, 712)],
            [(1475, 712), (1387, 650)],
        ],
        'shade': [
            [[(1764, 371), (1820, 418), (1860, 488), (1868, 560), (1850, 632), (1820, 680)], [(1820, 680), (1755, 772)], [(1755, 772), (1722, 750)], [(1722, 750), (1787, 655)], [(1787, 655), (1818, 602), (1828, 548), (1818, 488), (1794, 424), (1764, 371)]],
        ],
        'ink': [
            [[(1437, 566), (1530, 627)], [(1530, 627), (1523, 638)], [(1523, 638), (1430, 577)], [(1430, 577), (1437, 566)]],
            [[(1666, 708), (1760, 769)], [(1760, 769), (1753, 780)], [(1753, 780), (1659, 719)], [(1659, 719), (1666, 708)]],
        ],
        'glint': [
            [[(1387, 650), (1434, 572)], [(1434, 572), (1527, 633)], [(1527, 633), (1475, 712)], [(1475, 712), (1387, 650)]],
            [[(1612, 790), (1663, 714)], [(1663, 714), (1756, 775)], [(1756, 775), (1697, 852)], [(1697, 852), (1612, 790)]],
            [[(1505, 515), (1528, 458), (1582, 408), (1642, 386), (1703, 389)], [(1703, 389), (1640, 408), (1570, 446), (1505, 515)]],
        ],
    },
    # Drawn as wire: the middle line of one turn (y from the lowest point of its front), and how the
    # turns repeat. The AI icon has four turns: with three, the gaps stay open at 26 px. 'marks' = (from and to along the front strand, how far out from its middle, width).
    'spring': {
        'wire': 70, 'trim': 24, 'turns': 3, 'first': 374, 'pitch': 216,
        'start': [(1632, 128), (1560, 134), (1470, 160), (1398, 204)], 'start_from': 2,
        'front': [(1436, -262), (1390, -200), (1364, -125), (1390, -62), (1468, -18), (1600, 0), (1715, -9), (1792, -36), (1828, -62), (1837, -88)],
        'back': [(1837, -88), (1826, -108), (1795, -126), (1728, -139), (1645, -143), (1550, -130), (1475, -100), (1425, -62)],
        'marks': {
            'first': {'shade': [((0.50, 1.0), 23, 24)], 'glint': [((0.03, 0.30), -6, 22), ((0.47, 0.70), 2, 18), ((0.84, 0.99), -4, 18)]},
            'rest': {'shade': [((0.40, 1.0), 23, 24)], 'glint': [((0.10, 0.20), 2, 18), ((0.38, 0.66), 2, 18), ((0.82, 0.99), -4, 18)]},
        },
    },
}


def rb_thermometer_symbol(shorter):
    """The thermometer, from the circles and lines it is made of: a cream tube and bulb, with gold in
    both. Its tube is `shorter` than the AI icon's by that many of its pixels."""
    arc = lambda x, y, r, a0, a1, n=24: [(x + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), y + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    x, top, tube, by, bulb = 1626.5, 331 + shorter, 113.5, 1335, 217; turn = math.degrees(math.asin(tube / bulb)); neck = by - bulb * math.cos(math.radians(turn))      # the tube meets the bulb here
    cx, ctop, col, cbulb = 1626.5, 424 + shorter, 63.5, 178; lean = lambda sign: math.degrees(math.asin((col + sign * (cx - x)) / cbulb))
    left = arc(x, by, cbulb, 90, 270 - lean(-1)) + arc(cx, ctop, col, 180, 270); right = arc(x, by, cbulb, 90, -90 + lean(1)) + arc(cx, ctop, col, 0, -90)
    edges = lambda pts: [[a, b] for a, b in zip(pts, pts[1:] + pts[:1])]
    outline = arc(x, top, tube, 180, 360) + [(x + tube, neck)] + arc(x, by, bulb, -90 + turn, 270 - turn, 60)[1:-1] + [(x - tube, neck)]
    cream_l = arc(x, top, tube, 270, 180) + arc(x, by, bulb, 270 - turn, 90, 40) + [(x + 2, by + bulb), (x + 2, by + cbulb)] + left + [(x + 2, ctop - col), (x + 2, top - tube)]
    cream_r = arc(x, top, tube, 270, 360) + arc(x, by, bulb, -90 + turn, 90, 40) + [(x, by + cbulb)] + right
    tick = lambda y: edges(arc(1668, y, 16, 90, 270, 12) + [(x + tube, y - 16), (x + tube, y + 16)])
    return {
        'outline': edges(outline),
        'shade': [edges(arc(x, by, cbulb, 125, -35, 40) + [(x + (cbulb - 48 * math.sin(math.pi * k / 40) ** 0.8) * math.cos(math.radians(160 * k / 40 - 35)), by + (cbulb - 48 * math.sin(math.pi * k / 40) ** 0.8) * math.sin(math.radians(160 * k / 40 - 35))) for k in range(1, 40)]),
                  edges([(cx + col, ctop), (cx + col, by - 160), (cx + 34, by - 205), (cx + 34, ctop + 60)])],
        'glint': [edges(cream_l), edges(cream_r), edges(rb_stroke(arc(x, by, 134, 190, 246), 36, (True, True)))],
        'ink': [tick(y + (1 - (y - 331) / 1004) * shorter) for y in (476, 848)],
    }


def rb_smooth(points, per=8):
    """A curve through `points` (Catmull-Rom), its ends included."""
    P = [Vector(p) for p in points]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for t in (k / per for k in range(per)):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-2]]


def rb_curves(curves, per=8):
    """One closed outline from curves that meet at corners."""
    out = []
    for curve in curves:
        for q in (rb_smooth(curve, per) if len(curve) > 2 else [Vector(c) for c in curve]):
            if not out or (q - out[-1]).length > 1e-6:
                out.append(q)
    if (out[0] - out[-1]).length < 1e-6:
        out.pop()
    return [tuple(q) for q in out]


def rb_screen(origin):
    """(u, v, w) -> world, along the camera's own axes: right, up and toward it."""
    return lambda u, v, w=0.0: origin + RB_VIEW['right'] * u + RB_VIEW['up'] * v + RB_VIEW['back'] * w


def rb_stroke(path, width, caps=(False, False), n=28):
    """The closed outline of a line `width` wide along `path` (a list of points). Its ends are flat,
    or round where `caps` says so."""
    P = [Vector(q) for q in path]; r = width / 2; left, right = [], []
    for a, q, b in zip(P[:1] + P, P, P[1:] + P[-1:]):
        d = (b - a).normalized(); m = Vector((-d.y, d.x)) * r; left.append(q + m); right.append(q - m)

    def cap(c, start):
        turn = math.atan2(start.y - c.y, start.x - c.x); return [c + Vector((math.cos(turn - math.pi * k / n), math.sin(turn - math.pi * k / n))) * r for k in range(1, n)]
    out = left + (cap(P[-1], left[-1]) if caps[1] else []) + right[::-1] + (cap(P[0], right[0]) if caps[0] else [])
    return [tuple(q) for q in out]


def rb_taper(path, share, off, width):
    """A thin shape along part of a path, pointed at both ends: `share` = where it starts and ends
    along the path, `off` = how far to its right it lies."""
    P = [Vector(q) for q in path]; runs = [0.0]
    for a, b in zip(P, P[1:]):
        runs.append(runs[-1] + (b - a).length)

    def at(f):
        want = f * runs[-1]; k = next(i for i in range(1, len(runs)) if runs[i] >= want - 1e-9); d = (P[k] - P[k - 1]).normalized()
        return P[k - 1].lerp(P[k], (want - runs[k - 1]) / (runs[k] - runs[k - 1])), Vector((d.y, -d.x))
    up, down, n = [], [], 18
    for k in range(n + 1):
        q, m = at(share[0] + (share[1] - share[0]) * k / n); w = width / 2 * math.sin(math.pi * k / n) ** 0.6 if 0 < k < n else 0.0
        up.append(q + m * (off - w)); down.append(q + m * (off + w))
    return [tuple(q) for q in up + down[-2:0:-1]]


def rb_spring_strands(S):
    """The spring's wire, from the back to the front: [(path, round ends, its border's round ends, its
    shade shapes, its glints)], y down. Each turn is a front strand, which goes over the next turn,
    and a back strand. They meet at the right, where only the back one's border goes round the end."""
    front, back, n = S['front'], S['back'], S['turns']; move = lambda pts, k: [(x, y + S['first'] + S['pitch'] * k) for x, y in pts]; out = []
    for k in range(n):
        out.append((rb_smooth(move(back, k), 16), (True, False), (True, False), [], []))
    for k in reversed(range(n)):
        path = rb_smooth(S['start'] + move(front[S['start_from']:], 0) if k == 0 else move(front, k), 16)
        q = S['marks']['first' if k == 0 else 'rest']; flip = lambda rows: [rb_taper(path, share, -off, width) for share, off, width in rows]
        out.append((path, (k == 0, True), (k == 0, False), flip(q['shade']), flip(q['glint'])))
    return out


def rb_extent(col):
    """What a collection covers in the picture: (left, right, bottom, top)."""
    pts = [ob.matrix_world @ v.co for ob in col.objects if ob.type == 'MESH' for v in ob.data.vertices]
    xs, ys = [p.dot(RB_VIEW['right']) for p in pts], [p.dot(RB_VIEW['up']) for p in pts]
    return min(xs), max(xs), min(ys), max(ys)


def rb_grow_round(outline, by):
    """rb_grow, but with an arc round each corner that points outward."""
    P = [Vector(q) for q in outline]; n = len(P); area = sum(P[i - 1].x * P[i].y - P[i].x * P[i - 1].y for i in range(n)); side = 1 if area > 0 else -1; out = []
    for i in range(n):
        u, v = (P[i] - P[i - 1]).normalized(), (P[(i + 1) % n] - P[i]).normalized(); a, b = Vector((u.y, -u.x)) * side, Vector((v.y, -v.x)) * side
        if (u.x * v.y - u.y * v.x) * side > 1e-6:
            t0, t1 = math.atan2(a.y, a.x), math.atan2(b.y, b.x); span = (t1 - t0 + math.pi) % (2 * math.pi) - math.pi; steps = max(1, math.ceil(abs(span) / 0.2))
            out += [(P[i].x + by * math.cos(t0 + span * k / steps), P[i].y + by * math.sin(t0 + span * k / steps)) for k in range(steps + 1)]
        else:
            m = (a + b).normalized(); reach = by / max(0.35, m.dot(a)); out.append((P[i].x + m.x * reach, P[i].y + m.y * reach))
    return out


def rb_purpose_symbol(K, name, label, out=(0.0, 0.0)):
    """A gold symbol facing the camera, scaled to fit the standard slot and centred in it, its border
    included. The slot's corner is the bottom right corner of everything built so far; `out` moves
    it past that corner, right and down, as shares of its side. Returns the symbol's hosts."""
    S = RB_SYMBOLS[name]; grow = rb_grow_round if S.get('round') else rb_grow; strands = rb_spring_strands(S) if 'wire' in S else None
    outline = [q for path, caps, _, _, _ in strands for q in rb_stroke(path, S['wire'], caps)] if strands else rb_curves(S['outline'])
    x1, y1 = max(q[0] for q in outline), max(q[1] for q in outline); x0, y0 = min(q[0] for q in outline), min(q[1] for q in outline)
    left, right, bottom, top = rb_extent(K.col); inner, line = RB_CANVAS * (1 - 2 * RB_MARGIN), RB_LINE_PX['outer']
    side = 0.0
    for _ in range(12):                                         # the slot can widen the whole icon, which changes the scale
        long_side = max(max(right, right + out[0] * side) - left, top - min(bottom, bottom - out[1] * side))
        unit = long_side / (inner - line); side = (inner * math.sqrt(RB_SYMBOL_SLOT) - line) * unit      # the outer line is drawn half outside all round
    cx, cy = right + out[0] * side - side / 2, bottom - out[1] * side + side / 2; border = RB_SYMBOL_BORDER_PX * unit; k = side / max(x1 - x0, y1 - y0)
    for _ in range(30):
        grown = grow([(x * k, -y * k) for x, y in outline], border) if not strands else [q for path, _, caps, _, _ in strands for q in rb_stroke([(x * k, -y * k) for x, y in path], S['wire'] * k + 2 * border, caps)]; gx, gy = [q[0] for q in grown], [q[1] for q in grown]
        k *= side / max(max(gx) - min(gx), max(gy) - min(gy))
    dx, dy = cx - (min(gx) + max(gx)) / 2, cy - (min(gy) + max(gy)) / 2; grown = [(x + dx, y + dy) for x, y in grown]
    u, v = x1 * k + dx, -y1 * k + dy                            # the outline's lower right corner
    at = rb_screen(RB_VIEW['right'] * u + RB_VIEW['up'] * v)
    put = lambda w: (lambda x, y: at((x - x1) * k, (y1 - y) * k, w + 6.0))       # well toward the camera: in front of the metal, and above the ground
    flat = rb_screen(Vector((0.0, 0.0, 0.0)))
    if strands:                                                 # each strand has its own border and goes over the ones before it
        hosts = []; big = max(x1 - x0, y1 - y0)
        for j, (path, caps, round_border, shade, glint) in enumerate(strands):
            w = 0.15 * j; line = [(x * k + dx, -y * k + dy) for x, y in path]; trim = [q for q, p in zip(line, path) if (p - path[-1]).length > S['trim']] if caps[1] else line      # a front strand's border stops short, so that it does not cut into the strand behind
            if caps[1]:                                         # the rest of it goes behind that strand, so only its outer side shows
                tip = [q for q, p in zip(line, path) if (p - path[-1]).length < 3 * S['trim']]; low = 0.15 * (len(strands) - 1 - j)
                hosts.append(rb_prism(K, 'rb_symbol_tip_%d' % j, rb_stroke(tip, S['wire'] * k + 2 * border), lambda x, y, t: flat(x, y, t + 6.0 + low), -0.06, -0.01, rb_flat('ink_print'), label))
            hosts += [rb_prism(K, 'rb_symbol_border_%d' % j, rb_stroke(trim, S['wire'] * k + 2 * border, round_border), lambda x, y, t: flat(x, y, t + 6.0 + w), -0.06, -0.01, rb_flat('ink_print'), label),
                      rb_prism(K, 'rb_symbol_%s_%d' % (name, j), rb_stroke(line, S['wire'] * k, caps), lambda x, y, t: flat(x, y, t + 6.0 + w), 0.0, 0.05, rb_tone('symbol_gold', 1), label)]
            for part, shapes, mat, up in (('shade', shade, rb_tone('symbol_gold', 0), 0.056), ('glint', glint, rb_flat('cream_print'), 0.064)):
                for q, shape in enumerate(shapes):
                    rb_print(K, 'rb_symbol_%s_%d_%d' % (part, j, q), shape, put(w + up), mat, label, max_edge=big)
        for ob in hosts:
            pw_clean_water(ob)
        return [ob.name for ob in hosts]
    backing = rb_prism(K, 'rb_symbol_border', grown, lambda x, y, t: flat(x, y, t + 6.0), -0.06, -0.01, rb_flat('ink_print'), label)
    host = rb_prism(K, 'rb_symbol_' + name, outline, lambda x, y, t: put(t)(x, y), 0.0, 0.05, rb_tone('symbol_gold', 1), label)
    for ob in (backing, host):
        pw_clean_water(ob)
    edge = max(x1 - x0, y1 - y0)
    for part, mat, w in (('shade', rb_tone('symbol_gold', 0), 0.056), ('glint', rb_flat('cream_print'), 0.064), ('ink', rb_flat('ink_print'), 0.070)):
        for q, shape in enumerate(S[part]):
            rb_print(K, 'rb_symbol_%s_%d' % (part, q), rb_curves(shape, 5), put(w), mat, label, max_edge=edge)
    return [backing.name, host.name]


def rb_shaded(ob, value):
    """Set exactly how lit each point of an object counts as for the dots: value(point), from 0 to 1.
    Flat faces need it, because their light is the same all over and their dots cannot fade."""
    me = ob.data
    attrs = [me.attributes.get(n) or me.attributes.new(n, 'FLOAT', 'CORNER') for n in ('icon_stipple_clear', 'icon_shade_occlusion')]
    for loop in me.loops:
        attrs[0].data[loop.index].value = value(me.vertices[loop.vertex_index].co); attrs[1].data[loop.index].value = 1.0
    ob.pass_index = 0
    return ob


def rb_face(K, name, outline, place, mat, label, value=None, max_edge=0.08):
    """A flat patch on a face. With `value(point)` it carries dots; without, it has none."""
    ob = rb_print(K, name, outline, place, mat, label, max_edge=max_edge if value else 2.0)
    return rb_shaded(ob, value) if value else ob


def rb_edge_strip(K, name, path, width, place, mat, label, inward):
    """A thin flat strip along the edge of a flat face, just inside it. `inward` (1 or -1) = which side of the path the face is on."""
    rows = [Vector(q) for q in path]; outer, inner = [], []
    for a, q, b in zip(rows[:1] + rows, rows, rows[1:] + rows[-1:]):
        d = (b - a).normalized(); m = Vector((-d.y, d.x)) * inward; outer.append(tuple(q + m * 0.012)); inner.append(tuple(q + m * (0.012 + width)))
    return rb_face(K, name, outer + inner[::-1], place, mat, label)


def rb_trim_cell(poly, axis, limit, keep_below):
    """The part of a convex outline on one side of a line across `axis`."""
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        ina, inb = ((q[axis] <= limit) == keep_below or q[axis] == limit for q in (a, b))
        if ina:
            out.append(a)
        if ina != inb:
            f = (limit - a[axis]) / (b[axis] - a[axis]); out.append(tuple(u + (v - u) * f for u, v in zip(a, b)))
    return out


def rb_sheen(K, name, faces, along, radii, span, label):
    """The rainbow sheen: rings round a point on an edge, trimmed to each face. Two faces that share
    the edge carry the same bands. `faces` = [(place(s, t), width, the face's tone)], with s along
    the edge and t away from it; `along` = s of the rings' middle; `radii` = the sheen's outer and
    inner radius; `span` = the face's s from and to."""
    colours = [tuple(a + (b - a) * q / RB_SHEEN_STEPS for a, b in zip(c0, c1)) for c0, c1 in zip(RB_SHEEN, RB_SHEEN[1:]) for q in range(RB_SHEEN_STEPS)] + [RB_SHEEN[-1]]
    r0, r1 = radii; n = len(colours); fine = r0 / 60
    for f, (place, width, tone) in enumerate(faces):
        for k, colour in enumerate(colours):
            a, b = r0 + (r1 - r0) * k / n, r0 + (r1 - r0) * (k + 1) / n if k < n - 1 else 0.0
            fade = min(1.0, 0.55 + 0.15 * k)                    # the first bands are weaker, so it fades in
            rgb = tuple(x + (y - x) * RB_SHEEN_STRENGTH * fade for x, y in zip(tone, colour))
            rows = max(1, math.ceil((a - b) / fine)); cols = max(12, math.ceil(math.pi * a / fine)); vs, fs = [], []
            for i in range(rows):
                q0, q1 = a + (b - a) * i / rows, a + (b - a) * (i + 1) / rows
                for c in range(cols):
                    h0, h1 = math.pi * c / cols, math.pi * (c + 1) / cols
                    cell = [(along + q * math.cos(h), q * math.sin(h)) for q, h in ((q0, h0), (q0, h1), (q1, h1), (q1, h0))]
                    if q1 < 1e-9:
                        cell.pop()
                    for axis, limit, below in ((0, span[1], True), (0, span[0], False), (1, width, True)):
                        cell = rb_trim_cell(cell, axis, limit, below) if cell else cell
                    if len(cell) > 2:
                        fs.append(tuple(range(len(vs), len(vs) + len(cell)))); vs += [tuple(place(u, v)) for u, v in cell]
            if fs:
                ob = mesh(K, '%s_%d_%d' % (name, f, k), vs, fs, pw_flat('rb_sheen_%d_%d_%d' % tuple(round(v) for v in rgb), rb_lin(rgb)), False)
                pw_clean_water(ob); ob['part_label'] = label; ob.pass_index = 73


def rb_wavy_sheen(K, name, faces, curves, colours, bands, label, strength_=RB_SHEEN_STRENGTH, fade_out=False, keep=None):
    """A sheen whose flat bands run between `curves`, so that its edge can have humps. `curves` =
    [(k, points)], k rising from 0 to 1 across the sheen, every list of (s, t) points the same length;
    `colours` = [(k, colour)]. They lie on two faces unfolded about the edge they share: s along it,
    t away from it, positive on the first face and negative on the second, so each band carries over.
    `faces` = [(place(s, t) with t from 0 up, sign of t, width, (s from, to), the face's tone,
    value(point) for its dots or None)]. `strength_` = how far each band goes to its colour; `fade_out`
    weakens the last bands as well as the first; keep(face, s, t) leaves out the pieces it is false for."""
    rows = [(k, rb_smooth(pts, 10)) for k, pts in curves]

    def between(table, k, mix):
        for (k0, a), (k1, b) in zip(table, table[1:]):
            if k <= k1:
                return mix(a, b, (k - k0) / (k1 - k0))
        return table[-1][1]
    curve = lambda k: between(rows, k, lambda a, b, f: [u + (v - u) * f for u, v in zip(a, b)])
    shade = lambda k: between(colours, k, lambda a, b, f: tuple(u + (v - u) * f for u, v in zip(a, b)))
    for f, (place, sign, width, span, tone, value) in enumerate(faces):
        for n in range(bands):
            k0, k1 = n / bands, (n + 1) / bands; strength = strength_ * min(1.0, 0.55 + 0.15 * n)      # the first bands are weaker, so it fades in
            if fade_out:
                strength = strength_ * min(1.0, 0.25 * (n + 1), 0.20 * (bands - n))
            rgb = tuple(x + (y - x) * strength for x, y in zip(tone, shade((k0 + k1) / 2))); vs, fs = [], []
            for q in range(4):
                lower, upper = curve(k0 + (k1 - k0) * q / 4), curve(k0 + (k1 - k0) * (q + 1) / 4)
                for a, b, c, d in zip(lower, lower[1:], upper[1:], upper):
                    for cell in ([a, b, c], [a, c, d]):         # triangles, so that every piece is convex
                        cell = [(u.x, u.y * sign) for u in cell]
                        for axis, limit, below in ((0, span[1], True), (0, span[0], False), (1, width, True), (1, 0.0, False)):
                            cell = rb_trim_cell(cell, axis, limit, below) if cell else cell
                        if len(cell) > 2 and (not keep or keep(f, sum(q_[0] for q_ in cell) / len(cell), sum(q_[1] for q_ in cell) / len(cell))):
                            fs.append(tuple(range(len(vs), len(vs) + len(cell)))); vs += [tuple(place(u, v)) for u, v in cell]
            if fs:
                ob = noink(mesh(K, '%s_%d_%d' % (name, f, n), vs, fs, pw_flat('rb_sheen_%d_%d_%d' % tuple(round(v) for v in rgb), rb_lin(rgb)), False))
                pw_clean_water(ob); ob['part_label'] = label; ob.pass_index = 73
                if value:
                    rb_shaded(ob, value)


def rb_edge_wrap(x1, z1, r, end, lift=0.006, turn_deg=15.0):
    """Two surfaces that meet on the rounded edge (radius r) between a top at z1 and a side at x1:
    over(s, t) goes up and across the top, down(s, t) goes down the side. s is y, stopped at `end`.
    They meet `turn_deg` round the edge from the side, where its tone gives way to the top's."""
    turn = math.radians(turn_deg); cx, cz = x1 - r, z1 - r; y = lambda s: min(s, end - 0.004)
    on = lambda s, a: Vector((cx + (r + lift) * math.cos(a), y(s), cz + (r + lift) * math.sin(a)))

    def over(s, t):
        a = turn + t / r
        return on(s, a) if a < math.pi / 2 else Vector((cx - (t - (math.pi / 2 - turn) * r), y(s), z1 + lift))

    def down(s, t):
        a = turn - t / r
        return on(s, a) if a > 0 else Vector((x1 + lift, y(s), cz - (t - turn * r)))
    return over, down


def rb_by_face(ob, mats, pick):
    """Give each face the flat material mats[pick(face)]. No dots."""
    first = len(ob.data.materials)
    for m in mats:
        ob.data.materials.append(m)
    for poly in ob.data.polygons:
        poly.material_index = first + pick(poly)
    return pw_clean_water(ob)


def rb_rounded_square(x0, x1, z0, z1, r, n=6):
    return rb_rounded_rect(x0, x1, z0, z1, r, n)


RB_SYMBOLS['thermometer'] = rb_thermometer_symbol(360)      # easier to read at 60 px and below


# ------------------------------------------------------------------ Lightweight Alloy
# A hollow square section, a flat plate and a round rod on the ground. The section's width is 1;
# they lie along Y, with their near ends toward the camera.
RB_LIGHTWEIGHT = {
    'tube': {'x': (-0.50, 0.50), 'z': (0.0, 1.0), 'y': (0.0, 3.25), 'wall': 0.105, 'corner': (0.10, 0.055)},
    'plate': {'x': (-1.95, -0.60), 'z': (0.0, 0.20), 'y': (0.35, 3.55)},
    'rod': {'x': 0.80, 'r': 0.205, 'y': (-0.05, 2.00)},
    'sheen': (3.95, (2.25, 0.75)),              # where along the tube the rings' middle is; outer and inner radius
    'symbol': {'out': (0.0, 0.0)},
}


def rb_lightweight_alloy(K, P=RB_LIGHTWEIGHT, metal='alloy_grey'):
    L = {'tube': 1, 'hollow': 2, 'plate': 3, 'rod': 4, 'end': 5, 'symbol': 7}; hosts = []
    ramp = RB_PALETTE[metal]['ramp']; shade, mid, lit = (rb_tone(metal, i) for i in range(3)); edge = rb_tone(metal, 2, 0.85)
    side_rgb = tuple(a + (b - a) * 0.22 for a, b in zip(ramp[0], ramp[1])); side_m = pw_flat('rb_%s_side' % metal, rb_lin(side_rgb))

    def add(ob, label):
        ob['part_label'] = label; noink(ob); hosts.append(ob.name)
        return ob

    by_face = lambda ob, pick: rb_by_face(ob, (shade, side_m, mid, lit, edge), pick)

    # The plate: lit top with dots fading in toward its far corner, and a bright near and left edge.
    (x0, x1), (z0, z1), (y0, y1) = (P['plate'][k] for k in 'xzy')
    plate = add(rb_box(K, 'rb_lw_plate', (x0, x1), (y0, y1), (z0, z1), mid, L['plate'], 0.030), L['plate'])
    by_face(plate, lambda p: 3 if p.normal.z > 0.4 else 2 if p.normal.y < -0.4 else 1)
    top = lambda lift, z: (lambda u, v: Vector((u, v, z + lift)))
    far = lambda p: 0.80 - 0.34 * max(0.0, min(1.0, (p.y - y0) / (y1 - y0) * 1.25 - 0.35 + 0.35 * (p.x - x0) / (x1 - x0)))
    rb_face(K, 'rb_lw_plate_dots', [(x0 + 0.10, y0 + 0.10), (x1, y0 + 0.10), (x1, y1 - 0.08), (x0 + 0.10, y1 - 0.08)], top(0.002, z1), lit, L['plate'], far)
    rb_face(K, 'rb_lw_plate_near', [(x0 + 0.02, y0 + 0.02), (x1, y0 + 0.02), (x1, y0 + 0.085), (x0 + 0.02, y0 + 0.085)], top(0.004, z1), edge, L['plate'])
    rb_face(K, 'rb_lw_plate_left', [(x0 + 0.02, y0 + 0.02), (x0 + 0.115, y0 + 0.02), (x0 + 0.115, y1 - 1.40), (x0 + 0.02, y1 - 0.40)], top(0.004, z1), edge, L['plate'])

    # The tube: one closed ring of metal, its near end lit, dark inside.
    T = P['tube']; (x0, x1), (z0, z1), (y0, y1) = (T[k] for k in 'xzy'); w = T['wall']; ro, ri = T['corner']
    outer, inner = rb_rounded_square(x0, x1, z0, z1, ro), rb_rounded_square(x0 + w, x1 - w, z0 + w, z1 - w, ri); n = len(outer)
    vs = [(x, y, z) for loop, y in ((outer, y0), (outer, y1), (inner, y1), (inner, y0)) for x, z in loop]
    tube = mesh(K, 'rb_lw_tube', vs, [(a * n + i, a * n + (i + 1) % n, ((a + 1) % 4) * n + (i + 1) % n, ((a + 1) % 4) * n + i) for a in range(4) for i in range(n)], mid, False)
    bm = bmesh.new(); bm.from_mesh(tube.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(tube.data); bm.free()
    add(tube, L['tube'])
    within = lambda p: x0 + w * 0.5 < p.center.x < x1 - w * 0.5 and z0 + w * 0.5 < p.center.z < z1 - w * 0.5 and abs(p.normal.y) < 0.5
    by_face(tube, lambda p: 0 if within(p) else 4 if p.normal.y < -0.5 else 3 if p.normal.z > 0.35 else 1)
    # A thin lining shows the hollow: its left wall, which gets no light, and its floor, which gets a little.
    dark, floor = rb_blend(metal, 0, RB_INK_RGB, None, 0.55), rb_blend(metal, 0, RB_INK_RGB, None, 0.12)
    skins = [rb_rounded_square(x0 + w + e, x1 - w - e, z0 + w + e, z1 - w - e, ri - e) for e in (0.002, 0.008)]; m = len(skins[0])
    vs = [(x, y, z) for loop, y in ((skins[0], y0 + 0.002), (skins[0], y1 - 0.01), (skins[1], y1 - 0.01), (skins[1], y0 + 0.002)) for x, z in loop]
    lining = mesh(K, 'rb_lw_hollow', vs, [(a * m + i, a * m + (i + 1) % m, ((a + 1) % 4) * m + (i + 1) % m, ((a + 1) % 4) * m + i) for a in range(4) for i in range(m)], dark, False)
    bm = bmesh.new(); bm.from_mesh(lining.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 1.0], cuts=14, use_grid_fill=True); bm.to_mesh(lining.data); bm.free()
    add(lining, L['hollow']); lining.data.materials.append(floor); rb_shaded(lining, lambda p: 1.0)
    for poly in lining.data.polygons:
        wall = poly.normal.x > poly.normal.z
        poly.material_index = 0 if wall else 1
        for li in poly.loop_indices:
            depth = lining.data.vertices[lining.data.loops[li].vertex_index].co.y - y0
            lining.data.attributes['icon_stipple_clear'].data[li].value = 0.10 if wall else 0.62 - 0.25 * min(1.0, depth / 1.2)
    near_top, near_side = top(0.003, z1), lambda u, v: Vector((x1 + 0.003, u, v))
    low = lambda p: 0.90 - 0.48 * max(0.0, min(1.0, (z1 * 0.62 - p.z) / 0.55))
    rb_face(K, 'rb_lw_tube_side', [(y0 + 0.01, ro), (y1 - 0.01, ro), (y1 - 0.01, z1 - ro), (y0 + 0.01, z1 - ro)], near_side, side_m, L['tube'], low)
    along, radii = P['sheen']
    # The sheen runs on round the corner.
    turn = math.radians(15.0); over, down = rb_edge_wrap(x1, z1, ro, y1)
    rb_sheen(K, 'rb_lw_sheen', [(over, (x1 - x0 - 2 * ro) + (math.pi / 2 - turn) * ro, ramp[2]), (down, (z1 - z0 - 2 * ro) + turn * ro, side_rgb)], along, radii, (y0, y1 - 0.004), L['tube'])
    for part, a, b in (('left', x0 + 0.060, x0 + 0.125), ('right', x1 - 0.115, x1 - 0.060)):
        rb_face(K, 'rb_lw_tube_edge_' + part, [(a, y0 + 0.01), (b, y0 + 0.01), (b, y1 - 0.01), (a, y1 - 0.01)], top(0.008, z1), edge, L['tube'])

    # The rod, with its lit end and one streak along the top.
    R = P['rod']; r, rx = R['r'], R['x']; y0, y1 = R['y']; e = 0.022
    rod = pw_lathe_z(K, 'rb_lw_rod', [(0.0, y0), (r - e, y0), (r, y0 + e), (r, y1 - e), (r - e, y1), (0.0, y1)], rb_toon(metal, lights=(), tones=3), (0.0, 0.0), 96)
    for v in rod.data.vertices:
        v.co = Vector((rx + v.co.x, v.co.z, r - v.co.y))
    add(rod, L['rod']); rod.data.materials.append(lit)
    for poly in rod.data.polygons:
        if poly.normal.y < -0.2:                                # the end and its chamfer
            poly.material_index = 1
    ring = lambda q, t: (rx + q * math.cos(math.radians(t)), r + q * math.sin(math.radians(t)))
    rb_face(K, 'rb_lw_rod_rim', [ring(r - 0.012, t) for t in range(-30, 151, 6)] + [ring(r - 0.052, t) for t in range(150, -31, -6)], lambda u, v: Vector((u, y0 - 0.004, v)), edge, L['rod'])
    rb_face(K, 'rb_lw_rod_streak', [(96, y0 + 0.03), (112, y0 + 0.03), (112, y1 - 0.06), (96, y1 - 0.06)], lambda t, y: Vector((rx + (r + 0.004) * math.cos(math.radians(t)), y, r + (r + 0.004) * math.sin(math.radians(t)))), edge, L['rod'])

    hosts += rb_purpose_symbol(K, 'feather', L['symbol'], **P['symbol'])
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ Durable Alloy
# A hardened steel block and a triangular carbide cutting insert. The block's side is 1. Both were
# measured on the 2D icon; the insert lies on the ground with one side along the block's left face and a point toward us,
# cut flat.
RB_DURABLE = {
    'block': {'x': (-0.5, 0.5), 'y': (-0.5, 0.58), 'z': (0.0, 0.53), 'edge': 0.034},
    'insert': {'middle': (-0.02, -0.745), 'side': 0.220, 'cut': 0.362, 'round': 0.055, 'z': (0.0, 0.052, 0.116, 0.140), 'chamfer': 0.030, 'hole': 0.098},      # `side` and `cut`: how far its sides and its flat front point are from its middle
    # Read off the 2D icon: (how far along the right-hand top edge from its near end, how far across
    # the top, or down the right face if negative). Two humps, and warm, blue, warm in colour.
    'sheen': (
        (0.00, ((0.27, -0.62), (0.22, -0.40), (0.12, -0.20), (0.07, 0.0), (0.06, 0.24), (0.13, 0.46), (0.26, 0.53), (0.45, 0.46), (0.56, 0.56), (0.70, 0.75), (0.87, 0.80), (1.05, 0.88))),
        (0.22, ((0.37, -0.62), (0.32, -0.40), (0.21, -0.20), (0.17, 0.0), (0.16, 0.18), (0.23, 0.36), (0.35, 0.41), (0.54, 0.36), (0.65, 0.46), (0.78, 0.64), (0.93, 0.70), (1.08, 0.80))),
        (0.58, ((0.62, -0.62), (0.55, -0.40), (0.46, -0.20), (0.44, 0.0), (0.48, 0.12), (0.56, 0.22), (0.66, 0.24), (0.76, 0.23), (0.83, 0.34), (0.90, 0.50), (0.98, 0.60), (1.10, 0.74))),
        (0.78, ((0.80, -0.62), (0.75, -0.40), (0.69, -0.20), (0.69, 0.0), (0.71, 0.08), (0.77, 0.14), (0.82, 0.16), (0.87, 0.18), (0.91, 0.29), (0.95, 0.44), (1.02, 0.54), (1.14, 0.68))),
        (0.90, ((0.92, -0.62), (0.89, -0.40), (0.85, -0.20), (0.86, 0.0), (0.87, 0.06), (0.89, 0.10), (0.91, 0.13), (0.93, 0.17), (0.95, 0.28), (0.98, 0.42), (1.05, 0.52), (1.18, 0.64))),
        (1.00, ((1.30, -0.62), (1.30, -0.40), (1.30, -0.20), (1.30, 0.0), (1.30, 0.06), (1.30, 0.10), (1.30, 0.13), (1.30, 0.17), (1.30, 0.28), (1.30, 0.42), (1.30, 0.52), (1.30, 0.64))),
    ),
    'sheen_colours': ((0.00, (196, 166, 98)), (0.16, (208, 142, 78)), (0.28, (176, 108, 112)), (0.40, (104, 84, 128)), (0.58, (64, 104, 164)), (0.74, (104, 84, 128)), (0.84, (176, 108, 112)), (0.94, (214, 140, 70)), (1.00, (214, 140, 70))),
    'sheen_bands': 19,
    'symbol': {'out': (0.0, 0.0)},
}


def rb_insert_loop(I, inset=0.0, n=18):
    """The insert's outline, moved in by `inset`: two smooth corners away from us and a flat cut
    toward us (-Y). Every inset gives the same number of points."""
    cx, cy = I['middle']; a, d, r = I['side'] - inset, I['cut'] - inset, I['round'] - inset; far = 2 * (I['side'] - I['round'])
    c30, half = math.cos(math.radians(30)), (a - 0.5 * d) / math.cos(math.radians(30))
    arc = lambda at, t0: [(far * math.cos(math.radians(at)) + r * math.cos(math.radians(t0 + 120 * k / n)), far * math.sin(math.radians(at)) + r * math.sin(math.radians(t0 + 120 * k / n))) for k in range(n + 1)]
    corners = [(half, -d)] + arc(30, -30) + arc(150, 90) + [(-half, -d)]; out = []
    for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]):
        steps = n if math.hypot(x1 - x0, y1 - y0) > I['round'] * 2.5 else 4 if (x0, y0) == corners[-1] else 1
        out += [(cx + x0 + (x1 - x0) * k / steps, cy + y0 + (y1 - y0) * k / steps) for k in range(steps)]
    return out


def rb_durable_alloy(K, P=RB_DURABLE, metal='alloy_dark', carbide='alloy_carbide'):
    L = {'block': 1, 'insert': 2, 'symbol': 7}; hosts = []; sun = Vector(SUN_DIR)
    ramp = RB_PALETTE[metal]['ramp']; shade, mid, lit = (rb_tone(metal, i) for i in range(3)); edge = rb_tone(metal, 2, 0.85)
    side_rgb = tuple(a + (b - a) * 0.22 for a, b in zip(ramp[0], ramp[1])); side_m = pw_flat('rb_%s_side' % metal, rb_lin(side_rgb))

    def add(ob, label):
        ob['part_label'] = label; noink(ob); hosts.append(ob.name)
        return ob
    flat = lambda z: (lambda u, v: Vector((u, v, z)))
    ramp01 = lambda v: max(0.0, min(1.0, v))

    # The block: lit top, half-lit left face, and a right face that no light reaches.
    B = P['block']; (x0, x1), (y0, y1), (z0, z1), e = B['x'], B['y'], B['z'], B['edge']
    block = add(rb_box(K, 'rb_du_block', (x0, x1), (y0, y1), (z0, z1), mid, L['block'], e), L['block'])
    rb_by_face(block, (side_m, mid, lit), lambda f: 2 if f.normal.z > 0.35 else 2 if f.normal.x > 0.25 and f.normal.y < -0.25 else 0 if f.normal.x > 0.25 else 1)
    right = lambda q: 0.86 - 0.46 * ramp01(((q.y - y0) / (y1 - y0) * 0.9 + (z1 - q.z) / (z1 - z0) * 0.8 - 0.55) / 0.75)
    rb_face(K, 'rb_du_right', [(y0 + e, z0 + e), (y1 - e, z0 + e), (y1 - e, z1 - e), (y0 + e, z1 - e)], lambda u, v: Vector((x1 + 0.002, u, v)), side_m, L['block'], right, max_edge=0.04)
    rb_face(K, 'rb_du_left_glint', [(x0 + 0.055, z1 - 0.085), (x0 + 0.165, z1 - 0.115), (x0 + 0.055, z1 - 0.300)], lambda u, v: Vector((u, y0 - 0.003, v)), lit, L['block'])
    over, down = rb_edge_wrap(x1, z1, e, y1, lift=0.004); turn = math.radians(15.0); long_, wide = y1 - y0, x1 - x0
    curves = [(k, [(y0 + a * long_, c * wide) for a, c in pts]) for k, pts in P['sheen']]
    rb_wavy_sheen(K, 'rb_du_sheen', [(over, 1, wide - 2 * e + (math.pi / 2 - turn) * e, (y0 + e, y1 - e), ramp[2], None),
                                     (down, -1, z1 - z0 - 2 * e + turn * e, (y0 + e, y1 - e), side_rgb, right)], curves, P['sheen_colours'], P['sheen_bands'], L['block'])
    rb_face(K, 'rb_du_edge_left', [(x0 + e, y0 + e * 0.8), (x1 - e * 0.8, y0 + e * 0.8), (x1 - 0.070, y0 + 0.066), (x0 + e, y0 + 0.088)], flat(z1 + 0.007), edge, L['block'])
    rb_face(K, 'rb_du_edge_right', [(x1 - e * 0.8, y0 + e * 0.8), (x1 - e * 0.8, y1 - e), (x1 - 0.060, y1 - e), (x1 - 0.070, y0 + 0.066)], flat(z1 + 0.007), edge, L['block'])
    streak = rb_curves([[(x0 + 0.070, y0 + 0.130), (x0 + 0.148, y0 + 0.540), (x0 + 0.165, y1 - 0.070)], [(x0 + 0.165, y1 - 0.070), (x0 + 0.104, y0 + 0.540), (x0 + 0.070, y0 + 0.130)]])
    rb_face(K, 'rb_du_streak', streak, flat(z1 + 0.007), edge, L['block'])

    # The insert: straight sides in two tones, a chamfer round its top, and a hole right through.
    I = P['insert']; cx, cy = I['middle']; za, zb, zc, zd = I['z']; foot, rim = rb_insert_loop(I), rb_insert_loop(I, I['chamfer']); n = len(foot)
    angle = [math.atan2(y - cy, x - cx) for x, y in rim]; hole = [(cx + I['hole'] * math.cos(t), cy + I['hole'] * math.sin(t)) for t in angle]
    rings = [(foot, za), (foot, zb), (foot, zc), (rim, zd), (hole, zd), (hole, za)]
    vs = [(x, y, z) for pts, z in rings for x, y in pts]; m = len(rings)
    insert = mesh(K, 'rb_du_insert', vs, [(a * n + k, a * n + (k + 1) % n, ((a + 1) % m) * n + (k + 1) % n, ((a + 1) % m) * n + k) for a in range(m) for k in range(n)], mid, False)
    bm = bmesh.new(); bm.from_mesh(insert.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(insert.data); bm.free()
    add(insert, L['insert'])
    c_shade, c_mid, c_lit = (rb_tone(carbide, i) for i in range(3)); c_edge = rb_tone(carbide, 2, 0.85)
    bore = rb_blend(carbide, 0, RB_INK_RGB, None, 0.60); under = rb_blend(carbide, 0, RB_INK_RGB, None, 0.32)

    def pick(f):
        if math.hypot(f.center.x - cx, f.center.y - cy) < I['hole'] * 1.02 and abs(f.normal.z) < 0.5:
            return 4
        if f.normal.z > 0.2:
            return 2 if f.normal.z > 0.95 else 3
        return 1 if f.normal.y < -0.99 else 5 if f.center.z < zb else 0       # the flat cut is one plain face
    rb_by_face(insert, (c_shade, c_mid, c_lit, c_edge, bore, under), pick)
    rb_line(pw_circle_z(K, 'rb_du_hole_line', (cx, cy), zd + E, I['hole'], L['insert']))
    # Dots fade in along the side that faces right; the hole's far wall catches a little light.
    a = math.radians(-30.0); n_, t_ = Vector((math.cos(a), math.sin(a), 0.0)), Vector((-math.sin(a), math.cos(a), 0.0))
    half = (I['side'] - I['round']) * math.sqrt(3); near = -((I['cut'] - 0.5 * I['side']) / math.cos(math.radians(30)))      # the straight part of that side
    on_side = lambda u, v: Vector((cx, cy, v)) + n_ * (I['side'] + 0.002) + t_ * u
    rb_face(K, 'rb_du_insert_side', [(near, zb), (half, zb), (half, zc), (near, zc)], on_side, c_shade, L['insert'], lambda q: 0.80 - 0.36 * ramp01(((q - Vector((cx, cy, 0.0))).dot(t_) + half * 0.15) / (half * 1.1)), max_edge=0.03)
    away = math.atan2(-RB_VIEW['back'].y, -RB_VIEW['back'].x); hr = I['hole'] - 0.002
    rb_face(K, 'rb_du_hole_light', [(x, z) for x, z in ((-0.30, za), (-0.15, za), (0.0, za), (0.0, zd), (-0.15, zd), (-0.30, zd))], lambda u, v: Vector((cx + hr * math.cos(away - u), cy + hr * math.sin(away - u), v)), under, L['insert'])
    r = I['hole'] + 0.004
    rb_face(K, 'rb_du_hole_rim', [(cx + q * math.cos(math.radians(t)), cy + q * math.sin(math.radians(t))) for q, span in ((r, range(70, 201, 5)), (r + 0.016, range(200, 69, -5))) for t in span], flat(zd + 0.003), c_edge, L['insert'])

    hosts += rb_purpose_symbol(K, 'arm', L['symbol'], **P['symbol'])
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ Conductive Alloy
# Two busbar blanks, copper on grey, and two spools of wire. All sizes and places were worked back
# from the 2D icon through its camera; the copper bar's width is 1.
RB_CONDUCTIVE = {
    'copper': {'x': (-1.0, 0.0), 'y': (0.0, 2.45), 'z': (0.285, 0.570), 'edge': 0.022, 'hole': (-0.58, 0.383, 0.190)},
    'grey': {'x': (-0.84, 0.34), 'y': (-0.41, 2.00), 'z': (0.0, 0.285), 'edge': 0.022},
    # spools: axis, where it starts and ends along that axis, its middle across it, outer, wire and hole radius, flange thickness, turns
    'gold_spool': ('x', (0.53, 1.13), -1.56, (0.400, 0.335, 0.200), 0.070, 5),
    'copper_spool': ('y', (-1.11, -0.51), 1.01, (0.410, 0.345, 0.200), 0.070, 5),
    # along the grey bar: where the sheen starts and ends; how much it leans on the top and on the side
    'sheen': ((0.42, 1.03), 0.36, 0.10),
    'sheen_colours': ((0.00, (172, 160, 92)), (0.18, (190, 152, 74)), (0.32, (196, 112, 66)), (0.42, (176, 88, 100)), (0.52, (112, 70, 136)), (0.64, (68, 84, 146)), (0.78, (56, 104, 150)), (0.92, (92, 124, 138)), (1.00, (112, 128, 138))),
    'sheen_bands': 17,
    # the highlight on the copper bar, read off the 2D icon: its lower edge, then its upper edge back
    'streak': (((185, 440), (330, 384), (480, 346), (630, 310), (760, 260), (935, 180)), ((935, 180), (780, 214), (615, 263)), ((615, 263), (650, 226)), ((650, 226), (185, 431))),
    'symbol': {'out': (0.0, 0.0)},
}


def rb_turned(K, name, loop, place, mat, n=144):
    """A closed (u, r) loop turned about an axis: place(u, r, angle) puts each point in the world."""
    m = len(loop); vs = [tuple(place(u, r, 2 * math.pi * k / n)) for u, r in loop for k in range(n)]
    ob = mesh(K, name, vs, [(a * n + k, a * n + (k + 1) % n, ((a + 1) % m) * n + (k + 1) % n, ((a + 1) % m) * n + k) for a in range(m) for k in range(n)], mat, False)
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(ob.data); bm.free()
    return pw_smooth(ob, 30)


def rb_wire_spool(K, name, spec, wire, plastic, labels):
    """A spool with two flanges, a hole through it and turns of wire, lying on the ground."""
    axis, (a, b), across, (R, rw, rh), f, turns = spec; e = 0.030; hosts = []; L_flange, L_wire = labels
    if axis == 'x':
        place = lambda u, r, t: Vector((u, across + r * math.cos(t), R + r * math.sin(t)))
    else:
        place = lambda u, r, t: Vector((across + r * math.cos(t), u, R + r * math.sin(t)))
    radial = lambda q: math.hypot(q.y - across if axis == 'x' else q.x - across, q.z - R)
    unlit, lit_end = rb_blend(plastic, 0, plastic, 1, 0.35), rb_tone(plastic, 1)
    for k, (u0, u1) in enumerate(((a, a + f), (b - f, b))):
        ob = rb_turned(K, '%s_flange_%d' % (name, k), [(u0, rh), (u0, R - e), (u0 + e, R), (u1 - e, R), (u1, R - e), (u1, rh)], place, rb_toon(plastic, lights=(), tones=3))
        ob.data.materials.append(unlit); ob.data.materials.append(lit_end)
        for poly in ob.data.polygons:
            along = poly.normal.x if axis == 'x' else poly.normal.y
            if abs(along) > 0.95:
                poly.material_index = 1 if axis == 'x' else 2
        ob['part_label'] = L_flange; noink(pw_clean_water(ob)); hosts.append(ob.name)
    core = rb_turned(K, name + '_wire', [(a + f, rh), (a + f, rw), (b - f, rw), (b - f, rh)], place, rb_toon(wire, lights=(), tones=3))
    core.data.materials.append(rb_flat('bore'))
    for poly in core.data.polygons:
        if radial(poly.center) < rh * 1.05:
            poly.material_index = 1
    core['part_label'] = L_wire; noink(pw_clean_water(core)); hosts.append(core.name)
    half = Vector(SUN_DIR) + RB_VIEW['back']; t0 = math.atan2(half.z, half.y if axis == 'x' else half.x)      # where the light glances off the wire
    for k in range(turns):
        u0, u1 = a + f + (b - a - 2 * f) * k / turns, a + f + (b - a - 2 * f) * (k + 1) / turns; gap = (u1 - u0) * 0.16
        if k:
            rb_line(tagged_line(K, '%s_turn_%d' % (name, k), [tuple(place(u0, rw + E, 2 * math.pi * q / 96)) for q in range(96)], L_wire, closed=True))
        rb_face(K, '%s_glint_%d' % (name, k), [(u0 + gap, d) for d in (-0.15, -0.05, 0.05, 0.15)] + [(u1 - gap, d) for d in (0.15, 0.05, -0.05, -0.15)],
                lambda u, d: place(u, rw + 0.003, t0 + d), rb_tone(wire, 2, 0.60), L_wire)
    return hosts


def rb_conductive_alloy(K, P=RB_CONDUCTIVE, copper='alloy_copper', grey='alloy_silver'):
    L = {'copper': 1, 'grey': 2, 'symbol': 7}; hosts = []; ramp01 = lambda v: max(0.0, min(1.0, v))

    def add(ob, label):
        ob['part_label'] = label; noink(ob); hosts.append(ob.name)
        return ob

    def tones(metal):
        ramp = RB_PALETTE[metal]['ramp']; side = tuple(a + (b - a) * 0.15 for a, b in zip(ramp[0], ramp[1]))
        return {'ramp': ramp, 'side_rgb': side, 'side': pw_flat('rb_%s_side' % metal, rb_lin(side)), 'mid': rb_tone(metal, 1), 'lit': rb_tone(metal, 2), 'edge': rb_tone(metal, 2, 0.85)}

    def glint(name, x0, z0, z1, y0, label, mat):                # the triangle on a bar's near end
        rb_face(K, name, [(x0 + 0.055, z1 - 0.065), (x0 + 0.185, z1 - 0.125), (x0 + 0.055, z1 - 0.205)], lambda u, v: Vector((u, y0 - 0.003, v)), mat, label)
    flat = lambda z: (lambda u, v: Vector((u, v, z)))

    # The grey bar, with the sheen over the edge between its top and its right side.
    G_ = P['grey']; T = tones(grey); (x0, x1), (y0, y1), (z0, z1), e = G_['x'], G_['y'], G_['z'], G_['edge']
    bar = add(rb_box(K, 'rb_co_grey', (x0, x1), (y0, y1), (z0, z1), T['mid'], L['grey'], e), L['grey'])
    rb_by_face(bar, (T['side'], T['mid'], T['lit']), lambda f: 2 if f.normal.z > 0.35 else 2 if f.normal.x > 0.25 and f.normal.y < -0.25 else 0 if f.normal.x > 0.25 else 1)
    low = lambda q: 0.86 - 0.40 * ramp01((0.62 - (q.z - z0) / (z1 - z0)) / 0.55)
    rb_face(K, 'rb_co_grey_side', [(y0 + e, z0 + e), (y1 - e, z0 + e), (y1 - e, z1 - e), (y0 + e, z1 - e)], lambda u, v: Vector((x1 + 0.002, u, v)), T['side'], L['grey'], low, max_edge=0.05)
    over, down = rb_edge_wrap(x1, z1, e, y1, lift=0.004); turn = math.radians(15.0); (b0, b1), lean_top, lean_side = P['sheen']; long_ = y1 - y0
    line = lambda b: [(y0 + (b + t * (lean_top if t > 0 else lean_side)) * long_, t) for t in (-0.36, -0.24, -0.12, 0.0, 0.12, 0.24, 0.36, 0.50)]
    rb_wavy_sheen(K, 'rb_co_sheen', [(over, 1, 0.42, (y0 + e, y1 - e), T['ramp'][2], None), (down, -1, z1 - z0 - 2 * e + turn * e, (y0 + e, y1 - e), T['side_rgb'], low)],
                  [(0.0, line(b0)), (1.0, line(b1))], P['sheen_colours'], P['sheen_bands'], L['grey'])
    rb_face(K, 'rb_co_grey_edge', [(x1 - 0.062, y0 + e), (x1 - 0.018, y0 + e), (x1 - 0.018, y1 - e), (x1 - 0.062, y1 - e)], flat(z1 + 0.007), T['edge'], L['grey'])
    rb_face(K, 'rb_co_grey_near', [(x0 + e, y0 + e * 0.8), (x1 - 0.018, y0 + e * 0.8), (x1 - 0.018, y0 + 0.085), (x0 + e, y0 + 0.085)], flat(z1 + 0.007), T['edge'], L['grey'])
    rb_face(K, 'rb_co_grey_left', [(x0 + e, y0 + e), (x0 + 0.070, y0 + e), (x0 + 0.070, 0.0), (x0 + e, 0.0)], flat(z1 + 0.007), T['edge'], L['grey'])
    glint('rb_co_grey_glint', x0, z0, z1, y0, L['grey'], T['edge'])

    # The copper bar, with a bolt hole right through it.
    C = P['copper']; T = tones(copper); (x0, x1), (y0, y1), (z0, z1), e = C['x'], C['y'], C['z'], C['edge']; hx, hy, hr = C['hole']
    bar = rb_box(K, 'rb_co_copper', (x0, x1), (y0, y1), (z0, z1), T['mid'], L['copper'], e)
    cutter = pw_lathe_z(K, 'rb_co_cutter', [(0.0, z0 - 0.2), (hr, z0 - 0.2), (hr, z1 + 0.2), (0.0, z1 + 0.2)], T['mid'], (hx, hy), 96)
    cut = bar.modifiers.new('hole', 'BOOLEAN'); cut.operation = 'DIFFERENCE'; cut.solver = 'EXACT'; cut.object = cutter
    done = bpy.data.meshes.new_from_object(bar.evaluated_get(bpy.context.evaluated_depsgraph_get())); bar.modifiers.clear(); bar.data = done; bpy.data.objects.remove(cutter, do_unlink=True)
    bm = bmesh.new(); bm.from_mesh(done); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(done); bm.free()       # so that every face is convex
    done.materials.clear(); add(bar, L['copper']); wall = rb_blend(copper, 0, RB_INK_RGB, None, 0.45)
    in_hole = lambda f: math.hypot(f.center.x - hx, f.center.y - hy) < hr * 1.02 and abs(f.normal.z) < 0.5
    rb_by_face(bar, (T['side'], T['mid'], T['lit'], T['edge'], wall), lambda f: 4 if in_hole(f) else 2 if f.normal.z > 0.35 else 3 if f.normal.x > 0.25 and f.normal.y < -0.25 else 0 if f.normal.x > 0.25 else 1)
    right = lambda q: 0.86 - 0.44 * ramp01(((q.y - y0) / (y1 - y0) * 0.75 + (z1 - q.z) / (z1 - z0) * 0.65 - 0.48) / 0.55)
    rb_face(K, 'rb_co_side', [(y0 + e, z0 + e), (y1 - e, z0 + e), (y1 - e, z1 - e), (y0 + e, z1 - e)], lambda u, v: Vector((x1 + 0.002, u, v)), T['side'], L['copper'], right, max_edge=0.05)
    near = lambda q: 0.86 - 0.36 * ramp01(((q.x - x0) * 0.85 + (z1 - q.z) / (z1 - z0) * 0.60 - 0.62) / 0.60)
    rb_face(K, 'rb_co_near', [(x0 + e, z0 + e), (x1 - e, z0 + e), (x1 - e, z1 - e), (x0 + e, z1 - e)], lambda u, v: Vector((u, y0 - 0.002, v)), T['mid'], L['copper'], near, max_edge=0.05)
    for name, quad in (('right', [(x1 - 0.048, y0 + e), (x1 - 0.014, y0 + e), (x1 - 0.014, y1 - e), (x1 - 0.030, y1 - e)]), ('near', [(x0 + e, y0 + e * 0.8), (x1 - 0.014, y0 + e * 0.8), (x1 - 0.048, y0 + 0.075), (x0 + e, y0 + 0.075)]),
                       ('left', [(x0 + e, y0 + e), (x0 + 0.072, y0 + e), (x0 + 0.072, y1 - e), (x0 + e, y1 - e)])):
        rb_face(K, 'rb_co_edge_' + name, quad, flat(z1 + 0.007), T['edge'], L['copper'])
    back, flat_back = RB_VIEW['back'], math.hypot(RB_VIEW['back'].x, RB_VIEW['back'].y); sin_y, cos_y, sin_e = back.x / flat_back, -back.y / flat_back, back.z

    def from_icon(q):                                           # a point on the 2D icon's copper top, whose near corner is (540, 610) and whose width is 543 px
        u, v = (q[0] - 540) / 543, (610 - q[1]) / 543
        return x1 + u * cos_y - v * sin_y / sin_e, y0 + u * sin_y + v * cos_y / sin_e
    streak = [(max(x0 + e, min(x1 - e, x)), y) for x, y in rb_curves([[from_icon(q) for q in curve] for curve in P['streak']])]
    rb_face(K, 'rb_co_streak', streak, flat(z1 + 0.007), T['edge'], L['copper'])
    glint('rb_co_glint', x0, z0, z1, y0, L['copper'], T['edge'])
    rb_line(pw_circle_z(K, 'rb_co_hole_line', (hx, hy), z1 + E, hr, L['copper']))
    ring = lambda r, t: (hx + r * math.cos(math.radians(t)), hy + r * math.sin(math.radians(t)))
    away = math.atan2(-back.y, -back.x); mid_deg = math.degrees(away)
    rb_face(K, 'rb_co_hole_rim', [ring(hr + 0.004, mid_deg + t) for t in range(-95, 96, 5)] + [ring(hr + 0.030, mid_deg + t) for t in range(90, -91, -5)], flat(z1 + 0.004), T['edge'], L['copper'])
    for k, (d0, d1) in enumerate(((-0.62, -0.38), (-0.12, 0.16), (0.50, 0.70))):      # light on the hole's far wall
        rb_face(K, 'rb_co_hole_light_%d' % k, [(d, z0 + 0.13) for d in (d0, (d0 + d1) / 2, d1)] + [(d, z1 - 0.004) for d in (d1, (d0 + d1) / 2, d0)],
                lambda d, z: Vector((hx + (hr - 0.003) * math.cos(away + d), hy + (hr - 0.003) * math.sin(away + d), z)), T['side'], L['copper'])

    hosts += rb_wire_spool(K, 'rb_co_gold', P['gold_spool'], 'wire_gold', 'spool_dark', (3, 4))
    hosts += rb_wire_spool(K, 'rb_co_wire', P['copper_spool'], 'wire_copper', 'spool_dark', (5, 6))
    hosts += rb_purpose_symbol(K, 'bolt', L['symbol'], **P['symbol'])
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ Magnetic Core
# A cut wound core lying flat with its three legs toward us, and a closed wound core standing behind
# it. The 2D icon shows the cut one on its side with the closed one beside it, which read as "3D" or
# "30"; standing with its legs up, it read as a "W". Lying down, its cut ends show as three striped
# blocks. It keeps that icon's build: an outer U of three wraps round two inner Us. Its width is 1.
RB_MAGNETIC = {
    'cut': {'x': (0.0, 1.0), 'back': 0.70, 'legs': 0.70, 'high': 0.36, 'round': 0.20, 'wrap': 0.045, 'inner': 0.060, 'slot_round': 0.050, 'gap': 0.075},
    'closed': {'x': (0.28, 1.40), 'y': (0.84, 1.24), 'z': (0.0, 1.05), 'thick': 0.250, 'round': 0.300, 'wraps': 5},
    # along the closed core's outside, from where its top starts, over the corner and down: from and to; how it leans across the front and across the ribbon
    'sheen': ((0.12, 1.34), -0.25, 0.30),
    'sheen_colours': ((0.00, (176, 160, 100)), (0.14, (200, 152, 74)), (0.26, (204, 134, 84)), (0.39, (164, 92, 118)), (0.50, (112, 82, 146)), (0.66, (66, 106, 166)), (0.79, (82, 124, 138)), (0.91, (146, 142, 84)), (1.00, (126, 130, 116))),
    'sheen_bands': 19, 'sheen_wraps': 3,        # on the front it covers the outer wraps only
    'symbol': {'out': (0.0, 0.0)},
}


def rb_magnetic_core(K, P=RB_MAGNETIC, metal='alloy_core'):
    L = {'cut': 1, 'closed': 2, 'symbol': 7}; hosts = []; ramp01 = lambda v: max(0.0, min(1.0, v))
    ramp = RB_PALETTE[metal]['ramp']; side_rgb = tuple(a + (b - a) * 0.15 for a, b in zip(ramp[0], ramp[1])); side_m = pw_flat('rb_%s_side' % metal, rb_lin(side_rgb))
    mid, lit, edge = rb_tone(metal, 1), rb_tone(metal, 2), rb_tone(metal, 2, 0.85); deep = rb_blend(metal, 0, RB_INK_RGB, None, 0.40)
    arc = lambda cx, cz, r, a0, a1, n=16: [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]

    def add(ob, label):
        ob['part_label'] = label; noink(ob); hosts.append(ob.name)
        return ob

    strip = lambda name, path, width, place, label, inward: rb_edge_strip(K, name, path, width, place, edge, label, inward)

    # The closed core, standing behind: a ring of wound ribbon.
    C = P['closed']; (x0, x1), (y0, y1), (z0, z1), th, ro = C['x'], C['y'], C['z'], C['thick'], C['round']; n_ = 24
    loop = lambda d: rb_rounded_square(x0 + d, x1 - d, z0 + d, z1 - d, ro - d, n_)
    outer, inner = loop(0.0), loop(th); n = len(outer)
    vs = [(x, y, z) for pts, y in ((outer, y0), (outer, y1), (inner, y1), (inner, y0)) for x, z in pts]
    ring = mesh(K, 'rb_mc_closed', vs, [(a * n + k, a * n + (k + 1) % n, ((a + 1) % 4) * n + (k + 1) % n, ((a + 1) % 4) * n + k) for a in range(4) for k in range(n)], mid, False)
    bm = bmesh.new(); bm.from_mesh(ring.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(ring.data); bm.free()
    add(ring, L['closed']); cut1, cut2 = 37.5, 67.5             # how far round the outside (degrees from the top) the lit and the middle tones end
    within = lambda c: x0 + th * 0.9 < c.x < x1 - th * 0.9 and z0 + th * 0.9 < c.z < z1 - th * 0.9

    def pick(f):
        if f.normal.y < -0.5:
            return 1
        turn = math.degrees(math.atan2(f.normal.x, f.normal.z))
        if within(f.center):
            return 2 if f.normal.z > 0.6 else 3 if f.normal.x > 0.2 else 1
        return 2 if abs(turn) < cut1 else 1 if turn < cut2 else 0
    rb_by_face(ring, (side_m, mid, lit, deep), pick)
    right = lambda q: 0.86 - 0.42 * ramp01(((z1 - q.z) / (z1 - z0) * 1.1 + (q.y - y0) / (y1 - y0) * 0.55 - 0.62) / 0.55)
    rb_face(K, 'rb_mc_closed_side', [(y0 + 0.005, z0 + ro), (y1 - 0.005, z0 + ro), (y1 - 0.005, z1 - ro), (y0 + 0.005, z1 - ro)], lambda u, v: Vector((x1 + 0.002, u, v)), side_m, L['closed'], right, max_edge=0.05)
    flat_top = (x1 - x0) - 2 * ro; bend = ro * math.pi / 2; near_face = lambda u, v, y=y0: Vector((u, y - 0.005, v))

    def round_outside(s, d):                                    # s along the outside from where the top starts, d in from it
        if s < flat_top:
            return x0 + ro + s, z1 - d
        if s < flat_top + bend:
            a = (s - flat_top) / ro; return x1 - ro + (ro - d) * math.sin(a), z1 - ro + (ro - d) * math.cos(a)
        return x1 - d, z1 - ro - (s - flat_top - bend)

    def on_front(s, t):                                         # both start from the same raised edge, so no metal shows between them
        x, z = round_outside(s, t - 0.004); return Vector((x, y0 - 0.003, z))

    def on_ribbon(s, t):
        x, z = round_outside(s, -0.004); return Vector((x, y0 - 0.003 + t, z))
    (s0, s1), lean_front, lean_ribbon = P['sheen']; deep_, end = y1 - y0 - 0.017, flat_top + bend + (z1 - z0) - 2 * ro; t1, t2 = (flat_top + ro * math.radians(a) for a in (cut1, cut2))
    line = lambda q: [(q + t * (lean_front if t > 0 else -lean_ribbon) + (0.030 * math.sin(t * 14) if t < 0 else 0.0), t) for t in (-0.44, -0.34, -0.26, -0.18, -0.09, 0.0, 0.06, 0.12, 0.19)]
    rb_wavy_sheen(K, 'rb_mc_sheen', [(on_front, 1, th * P['sheen_wraps'] / C['wraps'] + 0.004, (0.0, end), ramp[1], None), (on_ribbon, -1, deep_, (0.0, t1), ramp[2], None),
                                     (on_ribbon, -1, deep_, (t1, t2), ramp[1], None), (on_ribbon, -1, deep_, (t2, end), side_rgb, right)],
                  [(0.0, line(s0)), (1.0, line(s1))], P['sheen_colours'], P['sheen_bands'], L['closed'])
    for k in range(1, C['wraps']):
        rb_line(tagged_line(K, 'rb_mc_closed_wrap_%d' % k, [(x, y0 - E, z) for x, z in loop(th * k / C['wraps'])], L['closed'], closed=True))
    strip('rb_mc_closed_edge', [round_outside(q * (t2 / 40), 0.0) for q in range(41)], 0.016, near_face, L['closed'], -1)
    xi0, xi1, zi0, r = x0 + th, x1 - th, z0 + th, ro - th
    strip('rb_mc_closed_sill', [(xi0 + r, zi0), (xi1 - r, zi0)] + arc(xi1 - r, zi0 + r, r, -90, 0)[1:] + [(xi1, z1 - th - r)], 0.016, near_face, L['closed'], -1)

    unlit = lambda q: 0.10                                      # no light reaches the walls inside that face right
    rb_face(K, 'rb_mc_window_wall', [(y0 + 0.004, zi0 + r), (y1 - 0.004, zi0 + r), (y1 - 0.004, z1 - th - r), (y0 + 0.004, z1 - th - r)], lambda u, v: Vector((xi0 + 0.002, u, v)), deep, L['closed'], unlit, max_edge=0.08)

    # The cut core, lying in front. It is drawn as (u, v): across, and from its back toward its legs' ends.
    U = P['cut']; (x0, x1), back, h, high, ro, w, c, rs = U['x'], U['back'], U['legs'], U['high'], U['round'], U['wrap'], U['inner'], U['slot_round']
    leg, foot = 3 * w + c, 3 * w + c; m0, m1 = (x0 + x1) / 2 - c, (x0 + x1) / 2 + c; front = back - h
    on_top = lambda lift: (lambda u, v: Vector((u, back - v, high + lift)))
    slots = ((x0 + leg, m0), (m1, x1 - leg))                    # left and right
    slot = lambda a, b: arc(b - rs, foot + rs, rs, 0, -90) + arc(a + rs, foot + rs, rs, 270, 180)      # its end wall, from right to left
    body = [(x0, h)] + arc(x0 + ro, ro, ro, 180, 270, 24) + arc(x1 - ro, ro, ro, 270, 360, 24) + [(x1, h), (slots[1][1], h)] + slot(*slots[1]) + [(m1, h), (m0, h)] + slot(*slots[0]) + [(slots[0][0], h)]
    cut = add(rb_prism(K, 'rb_mc_cut', body, lambda u, v, t: (u, back - v, t), 0.0, high, mid, L['cut']), L['cut'])
    rb_by_face(cut, (side_m, mid, lit, deep), lambda f: 2 if f.normal.z > 0.5 else 1 if f.normal.y < -0.5 else (3 if f.center.x < x1 - leg * 0.9 else 0) if f.normal.x > 0.2 else 1)
    shade = lambda q: 0.86 - 0.42 * ramp01(((high - q.z) / high * 0.75 + (q.y - front) / h * 0.75 - 0.60) / 0.55)
    rb_face(K, 'rb_mc_cut_side', [(front + 0.005, 0.005), (back - ro, 0.005), (back - ro, high - 0.005), (front + 0.005, high - 0.005)], lambda u, v: Vector((x1 + 0.002, u, v)), side_m, L['cut'], shade, max_edge=0.05)
    for k, (a, b) in enumerate(slots):
        rb_face(K, 'rb_mc_slot_wall_%d' % k, [(front + 0.004, 0.004), (back - foot - rs, 0.004), (back - foot - rs, high - 0.004), (front + 0.004, high - 0.004)], lambda u, v: Vector((a + 0.002, u, v)), deep, L['cut'], unlit, max_edge=0.08)
    xm, base, g = (x0 + x1) / 2, 3 * w, U['gap']                # where the inner Us meet, and the gap behind that
    trace = lambda name, pts: rb_line(tagged_line(K, name, [tuple(on_top(E)(u, v)) for u, v in pts], L['cut']))
    for k in (1, 2, 3):
        d = w * k
        trace('rb_mc_wrap_%d' % k, [(x0 + d, h)] + arc(x0 + ro, ro, ro - d, 180, 270, 24) + arc(x1 - ro, ro, ro - d, 270, 360, 24) + [(x1 - d, h)])
    trace('rb_mc_join', [(xm, h), (xm, (h + base + g) / 2), (xm, base + g)])
    for k, x in enumerate([x0 + w * q for q in (1, 2, 3)] + [xm] + [x1 - w * q for q in (3, 2, 1)]):      # the same wraps on the cut ends
        rb_line(tagged_line(K, 'rb_mc_end_%d' % k, [(x, front - E, high), (x, front - E, high / 2), (x, front - E, 0.004)], L['cut']))
    rb_face(K, 'rb_mc_gap', arc(xm - g, base + g, g, -90, 0) + arc(xm + g, base + g, g, 180, 270)[1:], on_top(0.004), rb_flat('bore'), L['cut'])
    ends = ((x0, x0 + leg), (m0, m1), (x1 - leg, x1))
    for k, (a, b) in enumerate(ends):
        rb_face(K, 'rb_mc_end_edge_%d' % k, [(a + 0.008, h - 0.006), (b - 0.008, h - 0.006), (b - 0.008, h - 0.030), (a + 0.008, h - 0.030)], on_top(0.005), edge, L['cut'])
    strip('rb_mc_cut_edge', [(x0, h - 0.030)] + arc(x0 + ro, ro, ro, 180, 250, 20), 0.018, on_top(0.005), L['cut'], 1)
    for k, (a, b) in enumerate(slots):
        strip('rb_mc_slot_%d' % k, [(a + rs, foot), (b - rs, foot)] + arc(b - rs, foot + rs, rs, -90, 0)[1:] + [(b, h - 0.030)], 0.016, on_top(0.005), L['cut'], -1)

    hosts += rb_purpose_symbol(K, 'magnet', L['symbol'], **P['symbol'])
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ Flexible Alloy
# A coil of springy strip with its loose end pulled out toward us, a bent copper alloy bellows, and a
# strand of seven wires. The coil's outer radius is 1; the camera looks along +Y.
RB_FLEXIBLE = {
    'strip': {'high': 0.47, 'thick': 0.075,
              # degrees wound (clockwise from above, from the side that faces us) and radius there; then its loose end
              'wound': ((0, 0.50), (90, 0.54), (180, 0.56), (270, 0.58), (360, 0.62), (450, 0.72), (540, 0.74), (630, 0.76), (720, 0.84), (810, 0.98), (900, 1.0), (990, 1.0)),
              'loose': ((0.955, -0.33), (0.80, -0.66), (0.58, -0.93), (0.34, -1.17), (0.10, -1.40))},
    # its middle line on the ground; outer and inner radius; ribs; its plain ends: length, radius, and the lip's length and radius
    'bellows': {'path': ((-0.97, -1.84), (-0.86, -1.62), (-0.66, -1.47), (-0.43, -1.44), (-0.21, -1.54), (-0.07, -1.73), (0.00, -1.90)), 'r': (0.185, 0.128), 'ribs': 9, 'end': (0.075, 0.135, 0.050, 0.168)},
    'cable': {'path': ((-0.88, -2.50), (-0.62, -2.33), (-0.28, -2.27), (0.05, -2.22), (0.53, -2.01), (1.06, -1.65), (1.53, -1.28)), 'r': 0.062, 'collar': (0.08, 0.19), 'collar_r': 0.072},
    # where it starts, along the strip from its loose end; how it leans
    'sheen': (0.06, -0.50),
    'sheen_colours': ((0.00, (176, 164, 128)), (0.08, (198, 162, 88)), (0.17, (202, 138, 74)), (0.26, (178, 104, 88)), (0.36, (132, 88, 118)), (0.46, (80, 86, 142)), (0.56, (56, 102, 148)), (0.66, (46, 106, 118)), (0.76, (52, 84, 108)), (0.87, (84, 62, 96)), (1.00, (108, 58, 84))),
    'sheen_bands': 19,
    'symbol': {'out': (0.0, 0.0)},
}


def rb_flexible_alloy(K, P=RB_FLEXIBLE, metal='alloy_strip', joint='alloy_joint', wire='alloy_silver'):
    L = {'coil': 1, 'lower': 2, 'upper': 3, 'cable': 4, 'pin': 5, 'collar': 6, 'symbol': 7}; hosts = []; ramp01 = lambda v: max(0.0, min(1.0, v))
    ramp = RB_PALETTE[metal]['ramp']; shade, mid, lit, edge = rb_tone(metal, 0), rb_tone(metal, 1), rb_tone(metal, 2), rb_tone(metal, 2, 0.85)
    deep, inside = rb_blend(metal, 0, RB_INK_RGB, None, 0.45), rb_blend(metal, 1, metal, 0, 0.25)
    unlit = lambda q: 0.10

    def add(ob, label):
        ob['part_label'] = label; noink(ob); hosts.append(ob.name)
        return ob

    # The coil: one strip, wound clockwise from the inside out, then pulled loose.
    C = P['strip']; h, th = C['high'], C['thick']; wound = rb_smooth(C['wound'], 36); turned = [q.x for q in wound]
    path = [Vector((q.y * math.cos(math.radians(-90 - q.x)), q.y * math.sin(math.radians(-90 - q.x)))) for q in wound]
    start = len(path) - 1; tail = rb_smooth([tuple(path[-6]), tuple(path[-1])] + list(C['loose']), 14)[14:]
    path += tail[1:]; turned += [990.0] * (len(path) - len(turned)); n = len(path)
    out = [Vector((-d.y, d.x)).normalized() for d in ((path[min(k + 1, n - 1)] - path[max(k - 1, 0)]) for k in range(n))]      # which way the strip's outside faces
    side = lambda k, by: path[k] + out[k] * by
    vs = [(q.x, q.y, z) for k in range(n) for q, z in ((side(k, -th / 2), h), (side(k, th / 2), h), (side(k, th / 2), 0.0), (side(k, -th / 2), 0.0))]
    fs = [(4 * k + a, 4 * k + (a + 1) % 4, 4 * k + 4 + (a + 1) % 4, 4 * k + 4 + a) for k in range(n - 1) for a in range(4)] + [(0, 1, 2, 3), tuple(4 * n - 4 + a for a in range(4))]
    coil = mesh(K, 'rb_fa_coil', vs, fs, mid, False)
    bm = bmesh.new(); bm.from_mesh(coil.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(coil.data); bm.free()
    add(coil, L['coil'])
    outside = lambda k: (4 if turned[k] < 630 and out[k].x > -0.6 else 0 if out[k].x > 0.86 else 2 if out[k].x < -0.55 and turned[k] >= 715 else 1)      # an inner turn's outside is in the gap, out of the light
    within = lambda k: 4 if out[k].x < -0.62 else 5             # the inside on the left faces right: no light reaches it
    rb_by_face(coil, (shade, mid, lit, edge, deep, inside), lambda f: 3 if f.index >= 4 * (n - 1) or f.index % 4 == 0 else outside(f.index // 4) if f.index % 4 == 1 else within(f.index // 4) if f.index % 4 == 3 else 1)

    def wall(name, ks, by, mat, value):                         # a patch on the strip's side, for dots
        rows = 8; q = [tuple(side(k, by)) for k in ks]
        vs_ = [(x, y, 0.006 + (h - 0.012) * r / rows) for r in range(rows + 1) for x, y in q]; m = len(q)
        ob = noink(mesh(K, name, vs_, [(r * m + c, r * m + c + 1, (r + 1) * m + c + 1, (r + 1) * m + c) for r in range(rows) for c in range(m - 1)], mat, False))
        ob['part_label'] = L['coil']; return rb_shaded(ob, value)
    runs = []
    for k in range(start):
        if within(k) == 4:
            if not runs or runs[-1][-1] != k:
                runs.append([k])
            runs[-1].append(k + 1)
    for i, ks in enumerate(runs):
        wall('rb_fa_unlit_%d' % i, ks, -th / 2 - 0.003, deep, unlit)
    front = [k for k in range(start) if 632 <= turned[k] < 800 and out[k].y < 0]
    for i, (ks, mat) in enumerate((([k for k in front if outside(k) == 0], shade), ([k for k in front if outside(k) == 1], mid))):
        wall('rb_fa_front_%d' % i, ks + ([ks[-1] + 1] if i == 0 else []), th / 2 + 0.003, mat, lambda q: 0.88 - 0.42 * ramp01((q.x + (h - q.z) * 0.5 - 0.10) / 0.50))      # in the loose end's shade
    rb_face(K, 'rb_fa_floor', [tuple(path[k]) for k in range(n) if turned[k] >= 722 and path[k].y > -0.75 or 722 <= turned[k] < 900][::3], lambda u, v: Vector((u, v, 0.004)), rb_flat('bore'), L['coil'])
    trace = lambda name, pts, label=L['coil']: rb_line(tagged_line(K, name, [tuple(q) for q in pts], label))
    trace('rb_fa_rim_in', [(*side(k, -th / 2 - 0.006), h + E) for k in range(n)])
    trace('rb_fa_rim_out', [(*side(k, th / 2 + 0.006), h + E) for k in range(n) if turned[k] < 630])
    trace('rb_fa_start', [(*side(0, by), h + E) for by in (-th / 2, 0.0, th / 2)])
    trace('rb_fa_end', [(*(side(n - 1, -th / 2 - 0.006) + (path[-1] - path[-2]).normalized() * 0.004), z) for z in (h, h / 2, 0.004)])

    # The sheen, on the outside of its loose end and round to the right. s runs from that end, t down.
    along = [0.0]
    for k in range(n - 1, 0, -1):
        along.append(along[-1] + (side(k, th / 2) - side(k - 1, th / 2)).length)

    def on_strip(s, t):
        k = next((i for i in range(1, n) if along[i] >= s), n - 1); f = (s - along[k - 1]) / (along[k] - along[k - 1])
        q = side(n - k, th / 2 + 0.002).lerp(side(n - 1 - k, th / 2 + 0.002), f); return Vector((q.x, q.y, h - t))
    turn = next(along[n - 1 - k] for k in range(n - 1, 0, -1) if out[k].x > 0.86); s0, lean = P['sheen']; s1 = next(along[n - 1 - k] for k in range(n - 1, 0, -1) if out[k].y > -0.02)      # as far round as we can see
    right = lambda q: 0.88 - 0.44 * ramp01(((q.x - 0.80) * 2.2 + (h - q.z) * 1.1 - 0.30) / 0.50)
    line = lambda q: [(q + lean * t + 0.022 * math.sin(t * 13), t) for t in (-0.02, 0.08, 0.16, 0.24, 0.32, 0.40, 0.49)]
    rb_wavy_sheen(K, 'rb_fa_sheen', [(on_strip, 1, h, (0.004, turn), ramp[1], right), (on_strip, 1, h, (turn, s1), ramp[0], right)],
                  [(0.0, line(s0)), (1.0, line(s1 + 0.24))], P['sheen_colours'], P['sheen_bands'], L['coil'])

    jedge, copper = rb_tone(joint, 2, 0.80), rb_toon(joint, lights=(), tones=3); light = Vector((-0.50, -0.45, 0.74)).normalized()

    def glint(name, place, mid_, size, label, n_=28):           # a cream oval; place(u, v)
        rb_print(K, name, [(mid_[0] + size[0] * math.cos(2 * math.pi * q / n_), mid_[1] + size[1] * math.sin(2 * math.pi * q / n_)) for q in range(n_)], place, jedge, label, max_edge=0.012)

    def bellows(W):
        ro, ri = W['r']; end, re, lip, rl = W['end']; row = [Vector(q) for q in rb_smooth(W['path'], 60)]; far = [0.0]
        for a, b in zip(row, row[1:]):
            far.append(far[-1] + (b - a).length)
        total = far[-1]; ribs = W['ribs']; pitch = (total - 2 * end) / ribs

        def frame(d):                                           # the middle line, and which way is sideways, d along it
            k = min(max(1, next((q for q in range(len(far)) if far[q] >= d), len(far) - 1)), len(far) - 1); f = (d - far[k - 1]) / (far[k] - far[k - 1])
            lo, hi = row[max(0, k - 4)], row[min(len(row) - 1, k + 3)]; t_ = (hi - lo).normalized(); return row[k - 1].lerp(row[k], f), Vector((t_.y, -t_.x))

        def radius(d):
            e_ = min(d, total - d)
            return rl if e_ < lip else re if e_ < end else ri + (ro - ri) * math.sin(math.pi * (((d - end) / pitch) % 1.0)) ** 0.7

        def on(d, a, r_):                                       # a = round from the top, r_ = from the middle
            c, side_ = frame(d); return Vector((*(c + side_ * r_ * math.sin(a)), ro + r_ * math.cos(a)))
        m_ = 96

        def piece(name, ds, label):                             # every rib is its own part: the ink between parts then also follows a rib that hides the next groove
            vs_ = [tuple(on(d, 2 * math.pi * c / m_, r_)) for d, r_ in ds for c in range(m_)]; q_ = len(ds)
            ob = mesh(K, name, vs_, [(a * m_ + c, a * m_ + (c + 1) % m_, (a + 1) * m_ + (c + 1) % m_, (a + 1) * m_ + c) for a in range(q_ - 1) for c in range(m_)] + [tuple(range(m_)), tuple((q_ - 1) * m_ + c for c in range(m_))], copper, False)
            bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(ob.data); bm.free()
            add(pw_smooth(ob, 40), label)
        for k in range(ribs):
            piece('rb_fa_rib_%d' % k, [(end + pitch * (k + f / 16), radius(end + pitch * (k + max(1e-4, min(f / 16, 1 - 1e-4))))) for f in range(17)], L['lower'] if k % 2 else L['upper'])
        for k, at_ in enumerate((lambda d: d, lambda d: total - d)):
            piece('rb_fa_cuff_%d' % k, [(at_(d), r_) for d, r_ in ((0.0, rl), (lip, rl), (lip + 0.001, re), (end, re))], L['pin'])
        for k in range(ribs):                                   # one highlight on each rib, where the light falls
            d = end + pitch * (k + 0.5); _, side_ = frame(d); toward = Vector((-0.30, -0.66, 0.69)); a0 = math.atan2(side_.x * toward.x + side_.y * toward.y, toward.z)      # between the light and us
            glint('rb_fa_rib_glint_%d' % k, lambda u, v, d=d, a0=a0: on(d + u, a0 + v / ro, radius(d + u) + 0.004), (0.0, 0.0), (pitch * 0.17, 0.065), L['lower'] if k % 2 else L['upper'])
        for k, d in enumerate((0.0, total)):                    # its open ends
            c, side_ = frame(d); out_ = Vector((side_.y, -side_.x)) * (1 if k else -1); out_ = out_ if (row[-1] - row[-5] if k else row[0] - row[4]).dot(out_) > 0 else -out_
            disc = lambda r_: [(r_ * math.cos(2 * math.pi * q / 48), r_ * math.sin(2 * math.pi * q / 48)) for q in range(48)]
            put_ = lambda lift, c=c, side_=side_, out_=out_: (lambda u, v: Vector((*(c + side_ * u + out_ * lift), ro + v)))
            rb_face(K, 'rb_fa_rim_%d' % k, disc(rl - 0.004), put_(0.003), jedge, L['pin']); rb_face(K, 'rb_fa_mouth_%d' % k, disc(rl * 0.74), put_(0.006), rb_flat('bore'), L['pin'])

    bellows(P['bellows'])

    # The cable: a straight-laid strand, with a collar round its cut end.
    B = P['cable']; r = B['r']; row = [Vector(q) for q in rb_smooth(B['path'], 14)]; m = len(row); ring_n = 48
    ahead = [(row[min(k + 1, m - 1)] - row[max(k - 1, 0)]).normalized() for k in range(m)]; near_ = [Vector((d.y, -d.x)) for d in ahead]      # `near_` = level, toward us
    around = lambda k, a, rr=r: Vector((*(row[k] + near_[k] * rr * math.sin(math.radians(a))), r + rr * math.cos(math.radians(a))))            # a = degrees from its top toward us

    def tube(name, ks, rr, mats, pick, label, lift=0.0):
        vs_ = [tuple(around(k, 360 * c / ring_n, rr) + Vector((0, 0, lift))) for k in ks for c in range(ring_n)]; q = len(ks)
        fs_ = [(i * ring_n + c, i * ring_n + (c + 1) % ring_n, (i + 1) * ring_n + (c + 1) % ring_n, (i + 1) * ring_n + c) for i in range(q - 1) for c in range(ring_n)] + [tuple(range(ring_n)), tuple((q - 1) * ring_n + c for c in range(ring_n))]
        ob = mesh(K, name, vs_, fs_, mats[0], False); bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(ob.data); bm.free()
        add(ob, label)
        rb_by_face(ob, mats, lambda f: pick(((f.index % ring_n + 0.5) * 360 / ring_n + 180) % 360 - 180) if f.index < (q - 1) * ring_n else len(mats) - 1)
        return ob
    wires = (*(rb_tone(wire, q) for q in range(3)), rb_tone(wire, 2, 0.80), rb_flat('bore'))
    tube('rb_fa_cable', range(m), r, wires, lambda a: 3 if 8 < a < 26 or 48 < a < 60 else 2 if a < 60 else 1 if a < 84 else 0, L['cable'])
    for i, a in enumerate((40, 84)):                            # the grooves between its wires
        trace('rb_fa_groove_%d' % i, [around(k, a, r + E) for k in range(m)], L['cable'])
    run = [0.0]
    for a, b in zip(row, row[1:]):
        run.append(run[-1] + (b - a).length)
    ks = [k for k in range(m) if B['collar'][0] <= run[k] <= B['collar'][1]]
    tube('rb_fa_collar', ks, B['collar_r'], wires[:4], lambda a: 3 if a < 30 else 2 if a < 60 else 1 if a < 95 else 0, L['collar'], B['collar_r'] - r)
    front, across = -ahead[0], near_[0]; face = lambda u, v: Vector((*(row[0] + front * 0.004 + across * u), r + v))
    for i, (u, v) in enumerate([(0.0, 0.0)] + [(0.64 * math.cos(math.radians(a)), 0.64 * math.sin(math.radians(a))) for a in range(30, 390, 60)]):
        rb_face(K, 'rb_fa_wire_%d' % i, [(r * (u + 0.27 * math.cos(math.radians(a))), r * (v + 0.27 * math.sin(math.radians(a)))) for a in range(0, 360, 20)], face, wires[3], L['cable'])

    hosts += rb_purpose_symbol(K, 'spring', L['symbol'], **P['symbol'])
    return {'hosts': hosts, 'labels': L, 'P': P}


# ------------------------------------------------------------------ High-Temperature Alloy
# A turbine vane on its block and a jet exhaust duct beside it. One unit is 1000 px of the enlarged AI
# icon. The block's near corner is at (x, 0); its front looks along -Y and its right side along +X.
RB_HOT = {
    'block': (0.54, 0.98, 0.235),
    # The vane's left and right edges: where each stands on the block, then how far right and up (as seen) it goes from there.
    'left': ((0.06, 0.12), ((0, 0), (28, 110), (65, 320), (100, 530), (125, 670), (155, 770), (202, 845), (290, 900))),
    'right': ((0.50, 0.88), ((0, 0), (14, 130), (42, 340), (72, 540), (108, 690), (150, 800), (212, 925), (285, 1060))),
    'section': (0.11, 0.28),                # how much it curves and how thick it is, as shares of its width
    # its upper and lower edge, as (share of the vane's width, share of the way down), from where each colour lies on the AI icon
    'sheen_curves': (((0.0, 0.24), (0.1, 0.23), (0.3, 0.17), (0.5, 0.06), (0.75, -0.03), (1.0, -0.06)), ((0.0, 0.44), (0.1, 0.49), (0.3, 0.58), (0.5, 0.62), (0.75, 0.59), (1.0, 0.50))),
    'sheen_colours': ((0.00, (186, 152, 92)), (0.10, (212, 144, 62)), (0.22, (194, 114, 60)), (0.34, (152, 84, 76)), (0.45, (112, 70, 94)), (0.56, (78, 74, 114)), (0.68, (44, 82, 118)), (0.80, (62, 96, 126)), (0.90, (92, 110, 130)), (1.00, (112, 118, 134))),
    'sheen_bands': 19,
    # Where its mouth is; (along it, radius) for its flaps, the ring that moves them, its barrel and its flange.
    'duct': {'at': (0.845, -0.16), 'flaps': 14, 'rests': (0.27, 0.82),
             'outside': ((0.0, 0.182), (0.08, 0.209), (0.16, 0.230), (0.235, 0.243), (0.236, 0.264), (0.300, 0.264), (0.301, 0.238), (0.795, 0.238), (0.796, 0.288), (0.850, 0.288)), 'bolts': 18},
    'symbol': {'out': (0.0, 0.0)},
}


def rb_vane_surface(P, right, rise):
    """The vane's surface, also used by its prop: slices between its two edges, from its foot (k = 0)
    to its tip (k = 1). `right` = the icon view's right, `rise` = how much one unit of height shows as."""
    bz = P['block'][2]; level = Vector((right.x, right.y, 0.0)).normalized(); away = Vector((-right.y, right.x, 0.0)); curve, thick = P['section']

    def side_of(spec):
        (x, y), moves = spec; return rb_smooth([tuple(Vector((x, y, bz)) + level * (a / 1000) + Vector((0, 0, b / 1000 / rise))) for a, b in moves], 10)
    lefts, rights = side_of(P['left']), side_of(P['right']); rows = len(lefts)

    def ends(k):
        q = max(0.0, min(1.0, k)) * (rows - 1); i = min(int(q), rows - 2); return lefts[i].lerp(lefts[i + 1], q - i), rights[i].lerp(rights[i + 1], q - i)

    def half(u):                                                # half its thickness: round at the right edge, thin at the left
        w = 1.0 - u; return max(0.004, 5 * thick * (0.2969 * math.sqrt(max(0.0, w)) - 0.1260 * w - 0.3516 * w ** 2 + 0.2843 * w ** 3 - 0.1036 * w ** 4)) if 0 < w else 0.0

    def on_vane(u, k, face=-1, lift=0.0):                       # face = -1 toward us, 1 behind
        a, b = ends(k); c = b - a; flat = Vector((c.x, c.y, 0.0)); n = Vector((-flat.y, flat.x, 0.0)).normalized(); n = n if n.dot(away) > 0 else -n
        return a + c * u + n * ((curve * 4 * u * (1 - u) + face * half(u)) * flat.length + face * lift)
    return ends, half, on_vane, rows


def rb_high_temperature_alloy(K, P=RB_HOT, metal='alloy_hot', steel='alloy_duct'):
    L = {'vane': 1, 'duct': 2, 'symbol': 7}; hosts = []; ramp01 = lambda v: max(0.0, min(1.0, v)); ramp = RB_PALETTE[metal]['ramp']
    shade, mid, lit, edge = rb_tone(metal, 0), rb_tone(metal, 1), rb_tone(metal, 2), rb_tone(metal, 2, 0.90)
    right, up, back = RB_VIEW['right'], RB_VIEW['up'], RB_VIEW['back']; away = Vector((-right.y, right.x, 0.0))

    def add(ob, label):
        ob['part_label'] = label; noink(ob); hosts.append(ob.name)
        return ob

    # The block.
    bx, by, bz = P['block']
    block = add(rb_prism(K, 'rb_ht_block', [(0, 0), (bx, 0), (bx, by), (0, by)], lambda u, v, t: (u, v, t), 0.0, bz, mid, L['vane']), L['vane'])
    rb_by_face(block, (shade, mid, lit), lambda f: 2 if f.normal.z > 0.5 else 0 if f.normal.x > 0.5 else 1)
    rb_face(K, 'rb_ht_block_side', [(0.005, 0.005), (by - 0.005, 0.005), (by - 0.005, bz - 0.005), (0.005, bz - 0.005)], lambda u, v: Vector((bx + 0.002, u, v)), shade, L['vane'],
            lambda q: 0.80 - 0.40 * ramp01(q.y / by * 1.1 + (bz - q.z) / bz * 0.4 - 0.1), max_edge=0.05)
    top = lambda u, v: Vector((u, v, bz + 0.003))
    rb_face(K, 'rb_ht_block_edge', [(0.010, 0.012), (bx - 0.012, 0.012), (bx - 0.012, by * 0.72), (bx - 0.060, 0.062), (0.010, 0.062)], top, edge, L['vane'])

    # The vane: slices between its two edges, from its foot (k = 0) to its tip (k = 1).
    ends, half, on_vane, rows = rb_vane_surface(P, right, up.z); curve = P['section'][0]
    m = 48; us = [0.5 - 0.5 * math.cos(math.pi * q / m) for q in range(m + 1)]; around = [(u, -1) for u in us] + [(u, 1) for u in us[-2:0:-1]]; n_ = len(around)
    vs = [tuple(on_vane(u, k / (rows - 1), f)) for k in range(rows) for u, f in around]
    for q in range(n_):                                         # its foot goes a little way into the block
        vs[q] = (vs[q][0], vs[q][1], bz - 0.01)
    vane = mesh(K, 'rb_ht_vane', vs, [(k * n_ + q, k * n_ + (q + 1) % n_, (k + 1) * n_ + (q + 1) % n_, (k + 1) * n_ + q) for k in range(rows - 1) for q in range(n_)] + [tuple(range(n_)), tuple((rows - 1) * n_ + q for q in range(n_))], mid, False)
    bm = bmesh.new(); bm.from_mesh(vane.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(vane.data); bm.free()
    add(vane, L['vane']); rb_by_face(vane, (mid, edge), lambda f: 1 if f.index == (rows - 1) * n_ + 1 else 0)
    # Its dots: they grow toward the lower right, as in the AI icon, measured as seen.
    dots = lambda q: 0.84 - 0.44 * ramp01(((q.dot(right) - 0.50) * 0.77 - (q.dot(up) - 0.28) * 0.64 + 0.04) / 0.30)
    front = lambda lift: (lambda u, v: on_vane(u, 1.0 - v, -1, lift * min(1.0, v / 0.003)))      # every layer meets the tip's edge, or bare metal shows between them
    grid = 60; gv = [tuple(front(0.002)(0.004 + 0.990 * a / grid, b / grid)) for b in range(grid + 1) for a in range(grid + 1)]
    patch = noink(mesh(K, 'rb_ht_vane_face', gv, [(b * (grid + 1) + a, b * (grid + 1) + a + 1, (b + 1) * (grid + 1) + a + 1, (b + 1) * (grid + 1) + a) for b in range(grid) for a in range(grid)], mid, False))
    patch['part_label'] = L['vane']; rb_shaded(patch, dots)
    c0, c1 = P['sheen_curves']
    rb_wavy_sheen(K, 'rb_ht_sheen', [(front(0.003), 1, 1.0, (0.004, 0.988), ramp[1], dots)], [(0.0, c0), (1.0, c1)], P['sheen_colours'], P['sheen_bands'], L['vane'])
    rb_print(K, 'rb_ht_vane_edge', [(0.004, 0.0), (0.075, 0.0), (0.045, 0.030), (0.030, 0.070), (0.026, 0.12), (0.026, 0.88), (0.029, 0.925), (0.040, 0.950), (0.065, 0.962), (0.12, 0.968), (0.25, 0.974), (0.60, 0.986), (0.97, 0.996), (0.97, 1.0), (0.004, 1.0)], front(0.007), edge, L['vane'], max_edge=0.02)
    # Its tip: cream round a grey middle.
    a, b = ends(1.0); c = b - a; flat = Vector((c.x, c.y, 0.0)); n = Vector((-flat.y, flat.x, 0.0)).normalized(); n = n if n.dot(away) > 0 else -n
    upward = c.cross(n).normalized(); upward = upward if upward.z > 0 else -upward; rim = 0.036
    inner = [(u, (curve * 4 * u * (1 - u) - half(u)) * flat.length + rim, (curve * 4 * u * (1 - u) + half(u)) * flat.length - rim) for u in (0.10 + 0.89 * q / 80 for q in range(81))]
    inner = [(u, lo, hi) for u, lo, hi in inner if hi - lo > 0.004]
    rb_print(K, 'rb_ht_tip', [(u, lo) for u, lo, _ in inner] + [(u, hi) for u, _, hi in inner[::-1]], lambda u, v: a + c * u + n * v + upward * 0.004, lit, L['vane'], max_edge=0.1)

    toward = back * 0.80 + up * 0.52 - right * 0.20; steel_m = rb_toon(steel, lights=(), tones=3)

    def axis(start, d):                                         # something turned about a line: at(along, radius, angle round from its top)
        p_ = Vector((d.y, -d.x, 0.0)).normalized(); q_ = p_.cross(d); q_ = q_ if q_.z > 0 else -q_
        return (lambda u, rr, ang: start + d * u + (p_ * math.sin(ang) + q_ * math.cos(ang)) * rr), math.atan2(toward.dot(p_), toward.dot(q_)), p_, q_

    def radius_of(pts):
        def radius(u):
            k = next((q for q in range(1, len(pts)) if pts[q][0] >= u), len(pts) - 1); f = (u - pts[k - 1][0]) / max(1e-9, pts[k][0] - pts[k - 1][0]); return pts[k - 1][1] + (pts[k][1] - pts[k - 1][1]) * f
        return radius

    def under_dots(ob, start, d):                               # dots along its underside
        def value(w):
            off = w - start - d * (w - start).dot(d)
            return 0.88 - 0.42 * ramp01((-off.dot(up) / max(off.length, 1e-6) + 0.20) / 0.90)
        rb_shaded(ob, value)
    ring_line = lambda name, at, u, rr, label: rb_line(tagged_line(K, name, [tuple(at(u, rr, 2 * math.pi * q / 96)) for q in range(96)], label, closed=True))
    streak = lambda name, at, a0, radius, wide, label: rb_print(K, name, [(a0 - w, u) for u, w in wide] + [(a0 + w, u) for u, w in wide[::-1]], lambda t_, u: at(u, radius(u) + 0.004, t_), edge, label, max_edge=0.04)

    def duct(D):                                                # it rests on its flange and the ring that moves its flaps
        out_ = [tuple(q) for q in D['outside']]; radius = radius_of(out_); (u0, u1), long = D['rests'], out_[-1][0]; rise = (radius(u1) - radius(u0)) / (u1 - u0)
        d = Vector((0.0, math.sqrt(1 - rise ** 2), rise)); start = Vector((*D['at'], radius(u1) * math.sqrt(1 - rise ** 2) - rise * u1)); at, a0, p_, q_ = axis(start, d)
        ob = add(rb_turned(K, 'rb_ht_duct', [(0.0, 0.003)] + out_ + [(long, 0.003)], at, steel_m), L['duct']); under_dots(ob, start, d)
        ring_u = [out_[4], out_[5], out_[8]]
        for k, (u, rr) in enumerate(ring_u + [(out_[7][0] - 0.002, out_[7][1])]):
            ring_line('rb_ht_duct_ring_%d' % k, at, u, rr + 0.001, L['duct'])
        for k in range(D['flaps']):                             # the gaps between its flaps
            t_ = a0 + 2 * math.pi * (k + 0.5) / D['flaps']      # so that the highlight falls on a flap
            rb_line(tagged_line(K, 'rb_ht_flap_%d' % k, [tuple(at(u, radius(u) + 0.004, t_)) for u, _ in out_[:3] + [(out_[3][0] - 0.008, 0.0)]], L['duct']))
        disc = lambda r_: [(r_ * math.cos(2 * math.pi * q / 72), r_ * math.sin(2 * math.pi * q / 72)) for q in range(72)]
        mouth = lambda lift: (lambda u, v: start - d * lift + p_ * u + q_ * v)
        rb_face(K, 'rb_ht_mouth_rim', disc(out_[0][1] + 0.001), mouth(0.003), edge, L['duct']); rb_face(K, 'rb_ht_mouth', disc(out_[0][1] - 0.024), mouth(0.006), rb_flat('bore'), L['duct'])
        fu = out_[8][0]; fr = (out_[7][1] + out_[8][1]) / 2
        for k in range(D['bolts']):
            t_ = 2 * math.pi * k / D['bolts']; m_ = at(fu - 0.004, fr, t_)
            rb_face(K, 'rb_ht_bolt_%d' % k, [(0.011 * math.cos(math.radians(q)), 0.011 * math.sin(math.radians(q))) for q in range(0, 360, 20)], lambda u, v, m_=m_: m_ + p_ * u + q_ * v, rb_flat('bore'), L['duct'])
        streak('rb_ht_duct_streak', at, a0, radius, [(0.325, 0.04), (0.345, 0.10), (0.37, 0.12), (fu - 0.07, 0.12), (fu - 0.045, 0.10), (fu - 0.025, 0.04)], L['duct'])
        streak('rb_ht_flap_streak', at, a0, radius, [(0.030, 0.02), (0.060, 0.08), (0.110, 0.11), (0.170, 0.10), (0.205, 0.03)], L['duct'])
    duct(P['duct'])

    hosts += rb_purpose_symbol(K, 'thermometer', L['symbol'], **P['symbol'])
    return {'hosts': hosts, 'labels': L, 'P': P}
