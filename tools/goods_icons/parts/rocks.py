# Rocks and lumps, as solids traced from their 2D icons. Outlines, faces and marks are in the 2D
# icon's pixels (512 wide). Each point also gets a depth, so a rock is a real closed solid that looks
# like its 2D icon from the icon's view. It stands on the ground, and its pits are real hollows.
from mathutils.geometry import delaunay_2d_cdt

RB_ROCK_UNIT = 1 / 200                      # world units per pixel of the 2D icon


def rb_rgb(rgb):
    """A flat colour."""
    rgb = tuple(round(v) for v in rgb)
    return pw_flat('rb_rgb_%d_%d_%d' % rgb, rb_lin(rgb))


def rb_round_loop(points, per=8):
    """A smooth closed curve through `points`."""
    n = len(points); P = [Vector(p) for p in points]; out = []
    for k in range(n):
        a, b, c, d = (P[(k + j) % n] for j in (-1, 0, 1, 2))
        for t in (j / per for j in range(per)):
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)))
    return out


def rb_within(p, ring):
    """Is a 2D point inside a closed outline?"""
    x, y = p; inside = False
    for (x0, y0), (x1, y1) in zip(ring, tuple(ring[1:]) + tuple(ring[:1])):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            inside = not inside
    return inside


def rb_refit(R):
    """Resizes, turns and moves a traced rock by R['fit'] = (the point it turns and grows about, its size,
    how far it then moves, how far it turns anticlockwise in degrees), in the 2D icon's pixels. There is one
    size for both directions, because the owner does not want anything stretched."""
    if 'fit' not in R:
        return R
    (ox, oy), size, (dx, dy), turn = R['fit']; c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn)); deep = size

    def move(p):
        x, y = (p[0] - ox) * size, (p[1] - oy) * size
        return ox + x * c + y * s + dx, oy - x * s + y * c + dy
    return dict(R, outline=tuple(move(p) for p in R['outline']), half=R['half'] * deep, ridges=tuple((*move(q), q[2] * deep) for q in R['ridges']),
                faces=tuple((m, tuple(move(p) for p in o), d and tuple(move(p) for p in d)) for m, o, d in R['faces']), pits=tuple((tuple(move(p) for p in o), w) for o, w in R['pits']))


def rb_rock(K, name, R, label, foot):
    """One rock. R['outline'] = its silhouette. R['ground'] = which of those corners touch the ground.
    R['half'] = how far its other corners are behind its front foot. R['ridges'] = (x, y, how far in front
    of that foot). R['faces'] = (material, outline, dots), later ones over earlier ones. Dots, if any, =
    (where they start, where they are fullest). R['pits'] = (outline, how deep, as a share of its width).
    R['recedes'] = its foot runs back along the ground as it rises in the picture, instead of straight across.
    `foot` = the y of the lowest point of the whole icon, which is at depth 0."""
    right, up, back = RB_VIEW['right'], RB_VIEW['up'], RB_VIEW['back']
    place = lambda x, y, d: (right * (x - 256) + up * (foot - y) + back * d) * RB_ROCK_UNIT
    grounded = lambda y: -(foot - y) * up.z / back.z        # the depth at which a point is on the ground
    ring = [tuple(p) for p in R['outline']]; hidden = R['half']
    feet = sorted((ring[k][0], grounded(ring[k][1])) for k in R['ground']); nearest = max(d for _, d in feet)

    def front(x):                                           # how far back its foot is, at each x
        if not R.get('recedes'):
            return nearest
        for (x0, d0), (x1, d1) in zip(feet, feet[1:]):
            if x0 <= x <= x1:
                return d0 + (d1 - d0) * (x - x0) / (x1 - x0)
        return feet[0][1] if x < feet[0][0] else feet[-1][1]
    anchors = [(x, y, grounded(y) if k in R['ground'] else max(front(x) - hidden, grounded(y) + 0.5)) for k, (x, y) in enumerate(ring)]
    anchors += [(x, y, front(x) + d) for x, y, d in R['ridges']]
    edges = lambda start, n: [(start + k, start + (k + 1) % n) for k in range(n)]
    flat = delaunay_2d_cdt([Vector(a[:2]) for a in anchors], edges(0, len(ring)), [], 0, 1e-4)
    net = [[(flat[0][i], anchors[flat[3][i][0]][2]) for i in f] for f in flat[2]]

    def depth(p):                                           # flat between the nearest three anchors
        best = None
        for (a, da), (b, db), (c, dc) in net:
            area = (b - a).cross(c - a)
            if abs(area) < 1e-6:
                continue
            u, v = (c - b).cross(p - b) / area, (a - c).cross(p - c) / area; w = 1 - u - v; out = -min(u, v, w)
            if best is None or out < best[0]:
                best = (out, u * da + v * db + w * dc)
            if out <= 1e-9:
                break
        return best[1]

    pits = [(rb_round_loop(p), deep) for p, deep in R['pits']]
    pts, lines = [], []
    for loop in [ring] + [list(f[1]) for f in R['faces']] + [p for p, _ in pits]:
        lines += edges(len(pts), len(loop)); pts += loop
    xs, ys = [p[0] for p in ring], [p[1] for p in ring]     # a grid inside it, fine enough for dots to fade
    pts += [(x + 0.37, y + 0.29) for x in range(int(min(xs)), int(max(xs)), 3) for y in range(int(min(ys)), int(max(ys)), 3) if rb_within((x, y), ring)]
    v2, _, tris, *_ = delaunay_2d_cdt([Vector(p) for p in pts], lines, [], 0, 1e-3)
    faces, kinds = [], []                                   # a kind is an index into R['faces'], or BACK or PIT
    BACK, PIT = len(R['faces']), len(R['faces']) + 1
    for t in tris:
        c = sum((v2[i] for i in t), Vector((0.0, 0.0))) / 3
        if rb_within(c, ring) and not any(rb_within(c, p) for p, _ in pits):
            faces.append(tuple(t)); kinds.append(max((k for k, f in enumerate(R['faces']) if rb_within(c, f[1])), default=0))
    used = sorted({i for f in faces for i in f}); new = {i: k for k, i in enumerate(used)}
    at = [v2[i] for i in used]; vs = [place(p.x, p.y, depth(p)) for p in at]; faces = [tuple(new[i] for i in f) for f in faces]
    # Its open edges: the silhouette, and one loop round each pit.
    pairs = {(f[k], f[(k + 1) % 3]) for f in faces for k in range(3)}; ahead = {a: b for a, b in pairs if (b, a) not in pairs}; loops = []
    while ahead:
        a = next(iter(ahead)); loop = []
        while a in ahead:
            loop.append(a); a = ahead.pop(a)
        loops.append(loop)
    assert len(loops) == 1 + len(pits), (name, 'open edges', len(loops))

    def stitch(a, b, kind):
        for k in range(len(a)):
            faces.append((a[k], b[k], b[(k + 1) % len(a)], a[(k + 1) % len(a)])); kinds.append(kind)

    def close(row, hub, kind):
        vs.append(hub)
        for k in range(len(row)):
            faces.append((row[k], len(vs) - 1, row[(k + 1) % len(row)])); kinds.append(kind)
    lit = {}; light = Vector(RB_LIGHT_CAM); cast = Vector((light.x, -light.y)) / light.z
    for loop in loops:
        P = [at[i] for i in loop]; mid = sum(P, Vector((0.0, 0.0))) / len(P); last = loop
        pit = next((q for q in pits if min((Vector(w) - P[0]).length for w in q[0]) < 0.5), None)
        if pit is None:                                     # the back, narrower than the front and never below the ground
            for shrink, deep in ((0.90, 0.55), (0.62, 1.0)):
                row = []
                for p, i in zip(P, loop):
                    q = mid + (p - mid) * shrink; w = place(q.x, q.y, front(q.x) - hidden * (1 + deep)); w.z = max(w.z, 0.0 if vs[i].z < 1e-4 else 0.01)
                    row.append(len(vs)); vs.append(w)
                stitch(last, row, BACK); last = row
            close(last, sum((vs[i] for i in last), Vector()) / len(last), BACK)
            continue
        # A round hollow. A point is lit if a line from it toward the light leaves through the opening.
        wide = max((p - mid).length for p in P); deep = pit[1]; middle = sum(depth(p) for p in P) / len(P); rows = 16
        lit.update({i: 0.5 for i in loop})
        for r in range(1, rows):
            c, s = math.cos(math.pi / 2 * r / rows), math.sin(math.pi / 2 * r / rows); row = []
            for p in P:
                q = mid + (p - mid) * c; row.append(len(vs)); vs.append(place(q.x, q.y, depth(p) * c + middle * (1 - c) - wide * deep * s))
                hit = (p - mid).normalized() * c + cast * deep * s; lit[row[-1]] = 0.5 + 0.5 * max(-1.0, min(1.0, 1.0 - hit.length))
            stitch(last, row, PIT); last = row
        close(last, place(mid.x, mid.y, middle - wide * deep), PIT); lit[len(vs) - 1] = 0.5 + 0.5 * max(-1.0, 1.0 - cast.length * deep)
    assert min(v.z for v in vs) > -1e-5, (name, 'below the ground', min(v.z for v in vs))

    if sum(vs[f[0]].dot(vs[f[k]].cross(vs[f[k + 1]])) for f in faces for k in range(1, len(f) - 1)) < 0:      # its faces point outward
        faces = [f[::-1] for f in faces]
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], faces); me.update()
    ob = K.obj(name, me, R['faces'][0][0], False); noink(ob); ob['part_label'] = label
    for m in [f[0] for f in R['faces'][1:]] + [R['back'], rb_stepped(name + '_pit', 'rb_lit', (0.5,), R['pit_tones'])]:
        me.materials.append(m)
    value = me.attributes.new('rb_lit', 'FLOAT', 'POINT')
    for i, v in lit.items():
        value.data[i].value = v
    rb_shaded(ob, lambda p: 1.0); clear = me.attributes['icon_stipple_clear'].data
    owners = {}                                             # no dots right beside another face, or they spill over onto it
    for f, kind in zip(faces, kinds):
        for i in f:
            owners.setdefault(i, set()).add(kind)
    for poly, kind in zip(me.polygons, kinds):
        poly.material_index = kind
        dots = R['faces'][kind][2] if kind < BACK else None
        if dots:
            a, b = (Vector(q) for q in dots)
            for li, vi in zip(poly.loop_indices, poly.vertices):
                clear[li].value = 1.0 if owners[vi] - {kind, BACK} else 0.78 - 0.30 * max(-0.3, min(1.0, (at[vi] - a).dot(b - a) / (b - a).length_squared))
    return ob


# ------------------------------------------------------------------ Slag
# Furnace clinker under a glassy teal crust, with bubble pits, and two chips in front of it.
RB_SLAG = {
    # To fill the frame, the lump is turned and the chips are bigger, with nothing stretched (owner). The
    # lump's raised side looks propped on the right-hand chip, and its foot is on the ground, further back.
    'foot': 469,
    'rock': {'fit': ((256, 354), 1.0, (0, 0), 24.0), 'recedes': True,
        'outline': ((47, 291), (56, 275), (73, 261), (78, 245), (94, 222), (131, 205), (154, 203), (170, 183), (200, 172), (218, 172), (249, 166), (286, 137), (327, 123), (369, 129), (394, 141), (406, 160),
                    (432, 176), (446, 202), (446, 213), (465, 231), (463, 259), (447, 290), (406, 317), (389, 342), (336, 354), (284, 350), (230, 349), (165, 342), (103, 329), (58, 316)),
        'ground': (23, 24, 26, 28, 29), 'half': 70,
        'ridges': ((200, 235, 0), (255, 290, 34), (335, 262, 30), (402, 235, 8), (322, 168, 0), (230, 185, -24), (120, 272, -40), (330, 318, 20), (300, 205, 14)),
        'faces': (
            ('grey', ((20, 100), (490, 100), (490, 380), (20, 380)), None),
            ('shade', ((50, 278), (76, 264), (93, 249), (108, 250), (117, 245), (136, 243), (146, 233), (152, 223), (135, 229), (98, 224), (80, 212), (50, 240)), None),
            ('lit', ((36, 291), (53, 290), (90, 285), (103, 274), (115, 271), (123, 266), (141, 261), (148, 252), (157, 265), (167, 273), (186, 277), (210, 268), (231, 242), (236, 224), (243, 237), (254, 245),
                     (241, 257), (262, 256), (284, 263), (296, 282), (294, 298), (285, 306), (272, 306), (250, 315), (238, 324), (212, 321), (221, 330), (236, 335), (262, 328), (287, 321), (306, 293), (320, 287),
                     (342, 288), (354, 284), (366, 272), (372, 250), (375, 227), (390, 217), (368, 212), (345, 228), (330, 232), (312, 240), (302, 257), (272, 249), (302, 216), (288, 211), (267, 209), (258, 214),
                     (244, 210), (234, 200), (210, 198), (195, 201), (176, 213), (152, 223), (146, 233), (136, 243), (117, 245), (108, 250), (93, 249), (76, 264), (50, 278)), None),
            ('shade', ((30, 290), (53, 290), (90, 285), (121, 299), (135, 310), (150, 350), (30, 350)), None),
            ('grey_right', ((375, 227), (390, 217), (401, 210), (407, 192), (424, 196), (432, 217), (444, 233), (480, 232), (480, 258), (437, 259), (414, 280), (395, 283), (383, 286), (366, 299), (345, 321),
                            (325, 324), (310, 331), (278, 356), (262, 356), (287, 321), (306, 293), (320, 287), (342, 288), (354, 284), (366, 272), (372, 250)), ((352, 238), (420, 290))),
            ('deep', ((278, 356), (310, 331), (325, 324), (345, 321), (366, 299), (383, 286), (379, 324), (400, 340), (400, 370), (278, 370)), None),
            ('shade', ((383, 286), (395, 283), (414, 280), (437, 259), (480, 257), (480, 310), (400, 340), (379, 324)), None),
            ('crack', ((288, 213), (302, 216), (314, 210), (334, 211), (356, 203), (368, 212), (390, 217), (401, 210), (407, 192), (424, 196), (440, 160), (420, 180), (390, 190), (355, 190), (300, 200)), None),
            ('crack_shade', ((430, 178), (424, 196), (432, 217), (444, 233), (480, 232), (480, 190), (446, 160)), None),
            ('glass', ((80, 227), (98, 224), (116, 227), (135, 229), (152, 223), (170, 215), (186, 205), (210, 198), (290, 200), (355, 196), (390, 198), (406, 188), (420, 187), (430, 178), (446, 160), (410, 100), (200, 100), (70, 200)), ((322, 160), (398, 186))),
            ('glass_shade', ((176, 213), (186, 204), (198, 198), (214, 194), (235, 192), (262, 192.5), (290, 195), (314, 197), (326, 194.5), (335, 191), (355, 196), (335, 207), (314, 206), (288, 213), (267, 211), (258, 216), (244, 212), (234, 202), (210, 200), (195, 203)), None),
            ('glass_lit', ((284, 194.5), (300, 195.2), (314, 196), (324, 193.4), (338, 183), (322, 188), (305, 192)), None),
            ('cream', ((170, 200), (175, 191), (182, 184), (192, 180), (207, 177), (192, 187)), None),
            ('cream', ((246, 189), (270, 176), (296, 171), (278, 182)), None),
            ('cream', ((291, 164), (317, 141), (330, 134), (360, 134), (336, 145), (320, 156)), None),
            ('cream', ((127, 216), (136, 210), (157, 208), (144, 216)), None),
            ('cream', ((81, 281), (97, 259), (117, 258), (104, 266)), None),
            ('cream', ((347, 228.5), (368, 217), (388, 219), (373, 227)), None)),
        'pits': ((((152, 245), (154, 232), (164, 220), (178, 211), (198, 209), (213, 211), (225, 218), (230, 228), (228, 237), (220, 247), (212, 258), (203, 264), (188, 266), (171, 265), (158, 257)), 1.45),
                 (((259, 229), (263, 221), (272, 219), (282, 222), (285, 229), (281, 235), (271, 238), (262, 236)), 1.45),
                 (((199, 303), (203, 289), (213, 275), (231, 262), (249, 255), (264, 254), (281, 259), (292, 269), (299, 285), (296, 299), (286, 307), (270, 311), (253, 318), (240, 325), (224, 326), (209, 319)), 1.45),
                 (((307, 259), (313, 247), (325, 239), (338, 237), (352, 240), (362, 248), (365, 260), (361, 270), (350, 276), (337, 281), (323, 279), (311, 271)), 1.45),
                 (((142, 289), (146, 280), (156, 277), (166, 279), (170, 287), (166, 296), (155, 300), (145, 297)), 1.45)),
    },
    'chips': (
        {'fit': ((147, 383), 1.45, (2, 86), 0.0), 'outline': ((79, 367), (83, 353), (103, 330), (127, 313), (172, 303), (184, 313), (190, 327), (209, 336), (216, 352), (197, 363), (188, 376), (130, 383), (105, 376)),
         'ground': (10, 11, 12), 'half': 16, 'ridges': ((132, 346, 10), (160, 328, 4), (180, 345, 8)),
         'faces': (
             ('lit', ((60, 290), (240, 290), (240, 400), (60, 400)), None),
             ('grey', ((160, 326), (172, 316), (184, 300), (230, 330), (205, 338), (187, 343), (178, 342), (170, 337)), None),
             ('lit', ((143, 345), (160, 326), (170, 337), (178, 342), (187, 343), (205, 338), (230, 345), (193, 359), (171, 359), (163, 369), (154, 388), (144, 371), (139, 357)), ((136, 326), (182, 372))),
             ('shade', ((60, 357), (86, 357), (110, 346), (132, 346), (139, 357), (144, 371), (154, 388), (154, 400), (60, 400)), None),
             ('shade', ((154, 400), (154, 388), (163, 369), (171, 359), (193, 359), (230, 345), (230, 400)), None),
             ('cream', ((109, 337), (128, 320), (154, 322), (134, 328)), None)),
         'pits': ()},
        {'fit': ((265, 388), 2.50, (22, 50), 0.0), 'outline': ((219, 379), (232, 361), (246, 346), (260, 340), (298, 353), (311, 364), (301, 380), (252, 388), (224, 384)),
         'ground': (6, 7, 8), 'half': 18, 'ridges': ((259, 366, 6),),
         'faces': (
             ('lit', ((200, 330), (330, 330), (330, 400), (200, 400)), None),
             ('grey', ((259, 366), (273, 361), (297, 360), (330, 358), (330, 400), (262, 400), (255, 376)), ((250, 358), (300, 384))),
             ('shade', ((200, 378), (223, 377), (239, 367), (259, 366), (255, 376), (262, 400), (200, 400)), None),
             ('cream', ((248, 361), (258, 347), (272, 350), (259, 354)), None)),
         'pits': ()}),
}


def rb_slag(K, metal, P=RB_SLAG):
    rock, glass = (RB_PALETTE[k]['ramp'] for k in (metal, 'slag_glass')); lighter = lambda rgb, by: tuple(v + by for v in rgb)
    tones = {'deep': rock[0], 'shade': lighter(rock[0], 8), 'grey': rock[1], 'grey_right': lighter(rock[1], 10), 'lit': rock[2], 'cream': RB_CREAM,
             'glass_shade': glass[0], 'glass': glass[1], 'glass_lit': glass[2], 'crack': RB_FLAT['slag_crack'], 'crack_shade': RB_FLAT['slag_crack_shade']}
    tones = {k: rb_rgb(v) for k, v in tones.items()}; hosts = []
    for k, R in enumerate((P['rock'],) + P['chips']):
        R = rb_refit(R); R = dict(R, back=tones['shade'], pit_tones=((34, 35, 39), (62, 62, 65)), faces=[(tones[m], outline, dots) for m, outline, dots in R['faces']])
        hosts.append(rb_rock(K, 'rb_slag_%d' % k, R, k + 1, P['foot']).name)
    return {'hosts': hosts, 'labels': {'rock': 1, 'chip_left': 2, 'chip_right': 3}, 'P': {'traced_from': 'slag.png', 'foot': P['foot']}}
