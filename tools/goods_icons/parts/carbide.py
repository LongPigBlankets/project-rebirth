# Calcium Carbide: three matte lumps, traced from the 2D icon with `rb_rock`, and a brass miner's lamp
# that burns the gas carbide gives off in water (owner).
from mathutils import Matrix

RB_CARBIDE = {
    'foot': 466,                                # the lumps are bigger and closer together than in the 2D icon, to fill the frame
    'tones': {'dark': (50, 54, 64), 'brown_dark': (80, 74, 74), 'mid': (94, 95, 104), 'brown': (126, 113, 104), 'brown_lit': (166, 151, 140), 'lit': (152, 154, 162), 'bright': (192, 192, 196), 'glint': (228, 217, 206)},
    'rocks': (
        {'fit': ((256, 366), 1.46, (0, 0), 0.0), 'outline': ((117, 265), (159, 204), (218, 169), (243, 163), (268, 143), (310, 135), (333, 123), (347, 126), (381, 172), (395, 219), (386, 262), (372, 330), (320, 352), (276, 357), (228, 366), (200, 361), (150, 335), (121, 295)),
         'ground': (12, 13, 14, 15), 'half': 80, 'ridges': ((280, 233, 10), (224, 340, 4), (214, 290, 8), (331, 152, -20), (354, 186, -6), (190, 235, -30), (330, 270, -2), (252, 171, -30)),
         'faces': (
             ('dark', ((90, 100), (420, 100), (420, 390), (90, 390)), ((290, 246), (346, 290))),
             ('brown_dark', ((420, 206), (384, 212), (350, 262), (366, 300), (420, 300)), None),
             ('brown_dark', ((90, 267), (121, 267), (150, 260), (174, 264), (180, 271), (214, 293), (214, 329), (224, 344), (219, 380), (90, 380)), None),
             ('brown_lit', ((90, 268), (121, 267), (150, 260), (163, 243), (166, 206), (155, 190), (90, 240)), None),
             ('brown', ((155, 190), (166, 206), (163, 243), (178, 238), (186, 235), (214, 208), (222, 183), (220, 172), (216, 150)), None),
             ('lit', ((150, 260), (163, 243), (178, 238), (186, 235), (214, 208), (236, 196), (244, 187), (252, 171), (266, 166), (272, 160), (282, 155), (304, 141), (312, 120), (345, 110), (340, 127), (337, 147), (331, 152),
                      (335, 171), (354, 186), (306, 199), (289, 217), (280, 233), (260, 232), (246, 240), (238, 247), (221, 255), (203, 253), (188, 259), (178, 264), (174, 264)), None),
             ('bright', ((216, 150), (220, 172), (222, 183), (214, 208), (236, 196), (244, 187), (252, 171), (266, 166), (272, 160), (282, 155), (304, 141), (312, 120), (262, 130)), None),
             ('bright', ((304, 141), (312, 120), (345, 110), (340, 127), (337, 147), (331, 152), (305, 163), (320, 150)), None),
             ('mid', ((345, 110), (340, 127), (337, 147), (331, 152), (335, 171), (354, 186), (361, 186), (378, 173), (410, 160), (370, 100)), ((338, 138), (376, 178))),
             ('mid', ((174, 264), (178, 264), (188, 259), (203, 253), (221, 255), (238, 247), (246, 240), (260, 232), (280, 233), (276, 246), (270, 258), (267, 272), (251, 307), (224, 344), (214, 329), (214, 293), (180, 271)), None),
             ('glint', ((150, 260), (176, 254), (198, 247), (220, 247), (236, 238), (254, 226), (270, 223), (290, 216), (280, 233), (260, 232), (246, 240), (238, 247), (221, 255), (203, 253), (188, 259), (178, 264), (174, 264)), None),
             ('glint', ((306, 199), (328, 189), (340, 180), (354, 186)), None)),
         'pits': ()},
        {'fit': ((125, 389), 1.10, (-10, 5), 0.0), 'outline': ((46, 363), (72, 304), (103, 290), (150, 303), (161, 323), (193, 336), (204, 362), (190, 372), (119, 389), (58, 382)),
         'ground': (7, 8, 9), 'half': 26, 'ridges': ((104, 332, 6), (160, 351, 6), (93, 325, 0), (130, 365, 4)),
         'faces': (
             ('dark', ((30, 280), (220, 280), (220, 400), (30, 400)), ((112, 352), (186, 374))),
             ('brown_lit', ((30, 370), (49, 362), (64, 300), (77, 306), (93, 323), (90, 350), (70, 362), (58, 378), (40, 400)), None),
             ('bright', ((60, 296), (77, 306), (93, 323), (104, 332), (112, 331), (148, 306), (158, 290), (103, 270)), None),
             ('lit', ((158, 290), (148, 306), (112, 331), (104, 332), (136, 337), (160, 351), (177, 345), (197, 352), (220, 350), (200, 320)), None),
             ('glint', ((104, 332), (138, 330), (161, 343), (178, 338), (197, 352), (177, 345), (160, 351), (136, 337)), None)),
         'pits': ()},
        {'fit': ((372, 389), 1.0, (-108, 31), 0.0), 'outline': ((280, 364), (281, 346), (298, 309), (338, 293), (357, 268), (402, 262), (441, 285), (463, 310), (467, 325), (455, 350), (449, 367), (410, 389), (385, 385), (343, 386), (322, 389), (293, 383)),
         'ground': (11, 12, 13, 14, 15), 'half': 24, 'ridges': ((338, 338, 8), (365, 324, 10), (377, 303, 0), (306, 330, -6), (400, 350, 10)),
         'faces': (
             ('dark', ((260, 250), (490, 250), (490, 400), (260, 400)), ((356, 344), (420, 384))),
             ('brown_dark', ((436, 318), (470, 300), (490, 330), (480, 400), (404, 400), (420, 366)), None),
             ('lit', ((283, 364), (306, 330), (301, 311), (331, 308), (352, 295), (358, 271), (370, 281), (369, 285), (377, 303), (365, 324), (356, 325), (338, 338), (322, 341), (313, 349)), None),
             ('bright', ((270, 370), (283, 364), (306, 330), (301, 311), (331, 308), (352, 295), (358, 271), (345, 250), (290, 290), (265, 345)), None),
             ('bright', ((345, 250), (358, 271), (370, 281), (390, 264), (400, 250)), None),
             ('brown', ((400, 250), (390, 264), (370, 281), (369, 285), (377, 303), (365, 324), (420, 308), (445, 293), (490, 270), (440, 250)), ((392, 276), (446, 296))),
             ('mid', ((270, 370), (283, 364), (313, 349), (322, 341), (338, 338), (332, 350), (319, 386), (318, 400), (270, 400)), None),
             ('glint', ((283, 364), (300, 350), (318, 338), (334, 331), (352, 320), (365, 324), (356, 325), (338, 338), (322, 341), (313, 349)), None)),
         'pits': ()},
    ),
    # The lamp: where its middle stands (the 2D icon's x, y), and its can's radius in the icon's pixels.
    # Its own lengths are in can radii.
    'lamp': {'at': (402, 440), 'r': 66, 'turn': -32.0,                                          # which way the reflector faces: degrees round to the left of toward us
             'can': ((0.0, 0.0), (0.92, 0.0), (0.98, 0.03), (1.0, 0.09), (1.0, 0.94), (0.0, 0.94)),
             'ring': ((0.0, 0.94), (1.06, 0.94), (1.10, 0.98), (1.10, 1.12), (1.06, 1.16), (0.0, 1.16)),
             'tank': ((0.0, 1.16), (0.84, 1.16), (0.86, 1.20), (0.86, 1.80), (0.83, 1.92), (0.74, 2.02), (0.60, 2.07), (0.0, 2.07)),
             'valve': ((0.0, 2.07), (0.20, 2.07), (0.20, 2.20), (0.11, 2.22), (0.11, 2.42), (0.0, 2.42)), 'lever': (0.085, 0.62, 2.36),      # its radius, length and height
             'dish': ((0.0, 0.12), (0.06, 0.39), (0.18, 0.72), (0.32, 0.96), (0.37, 0.985), (0.41, 0.96), (0.38, 0.905), (0.24, 0.70), (0.13, 0.39), (0.08, 0.12)), 'dish_at': (1.08, 1.62),      # how far out its back is, and how high
             'burner': (0.09, 0.20), 'flame': ((0.0, 0.0), (0.13, 0.04), (0.25, 0.17), (0.29, 0.33), (0.25, 0.52), (0.14, 0.76), (0.0, 1.08))},
}


def rb_carbide_lamp(K, P, labels):
    """The lamp, standing at the origin, in can radii. Returns its solid parts."""
    L_can, L_tank, L_dish, L_flame, L_ring = labels; solids = []; Z = Vector((0.0, 0.0, 1.0)); t = math.radians(P['turn'])
    face = Vector((math.sin(t), -math.cos(t), 0.0)); level = Z.cross(face); brass = rb_toon('lamp_brass', lights=(), tones=3)

    def part(ob, label):
        ob['part_label'] = label; noink(ob); solids.append(ob)
        return ob
    part(pw_lathe_z(K, 'rb_lamp_can', P['can'], brass, (0.0, 0.0), 144), L_can); part(pw_lathe_z(K, 'rb_lamp_tank', P['tank'], brass, (0.0, 0.0), 144), L_tank)
    part(pw_lathe_z(K, 'rb_lamp_ring', P['ring'], brass, (0.0, 0.0), 144), L_ring); part(pw_lathe_z(K, 'rb_lamp_valve', P['valve'], brass, (0.0, 0.0), 64), L_can)
    for ob in solids:                                       # too small for dots
        pw_clean_water(pw_smooth(ob, 30))
    for name, wide, left, (z0, z1), label in (('can', 1.0, (4.0, 14.0), (0.14, 0.78), L_can), ('can_thin', 1.0, (18.0, 21.0), (0.14, 0.78), L_can), ('tank', 0.86, (4.0, 16.0), (1.28, 1.74), L_tank)):
        rb_strip(K, 'rb_lamp_shine_' + name, lambda z, q=wide: q, (0.0, 0.0), left, (z0, z1), label, 0.01)
    r, long, high = P['lever']; way = (RB_VIEW['right'] * 0.9 + face * -0.2).normalized(); way = Vector((way.x, way.y, 0.0)).normalized()
    part(pw_clean_water(K.sweep('rb_lamp_lever', [tuple(Z * high + way * q) for q in (-0.16, 0.1, 0.35, long)], r, rb_tone('lamp_brass', 2), seg=24)), L_tank)
    out, up = P['dish_at']; back = face * out + Z * up
    dish = rb_turned(K, 'rb_lamp_dish', list(P['dish']), lambda u, q, a: back + face * u + (level * math.cos(a) + Z * math.sin(a)) * q, rb_tone('lamp_steel', 0))
    out_of = lambda f: ((f.center - back) - face * (f.center - back).dot(face)).length
    rb_by_face(dish, (rb_tone('lamp_steel', 0), rb_tone('lamp_steel', 2), rb_rgb((96, 110, 132))), lambda f: 1 if out_of(f) > 0.91 else 2 if f.normal.dot(face) > 0.1 else 0)
    part(dish, L_dish)
    # Inside it, the lower right faces the light.
    glow = [math.radians(a) for a in range(268, 381, 4)]; n = len(glow) - 1; wide = lambda k: 0.12 * math.sin(math.pi * k / n) ** 0.7
    inside = lambda q, a: back + face * (0.24 + (q - 0.70) * (0.14 / 0.205 if q > 0.70 else 0.11 / 0.31) + 0.012) + (level * math.cos(a) + Z * math.sin(a)) * q
    rb_print(K, 'rb_lamp_dish_glow', [(0.84, a) for a in glow] + [(0.84 - 2 * wide(k), glow[k]) for k in range(n - 1, 0, -1)], inside, rb_tone('lamp_steel', 1), L_dish, max_edge=0.08)
    r, reach = P['burner']; part(pw_clean_water(K.sweep('rb_lamp_burner', [tuple(back + face * q) for q in (-0.34, -0.15, 0.05, reach)], r, rb_tone('lamp_brass', 0), seg=32)), L_dish)
    # The flame burns in the middle of the reflector, with a paler middle of its own.
    curve = [tuple(q) for q in rb_smooth(P['flame'], 6)]; curve = [(0.0, curve[0][1])] + curve[1:-1] + [(0.0, curve[-1][1])]
    tip = back + face * (reach + 0.12) - Z * 0.40
    flame = pw_lathe_z(K, 'rb_lamp_flame', [(max(a, 0.0), b) for a, b in curve], rb_flat('flame_orange'), (0.0, 0.0), 64); flame.data.transform(Matrix.Translation(tip)); part(pw_clean_water(flame), L_flame)
    mid = [(a * 0.52, 0.08 + b * 0.60) for a, b in curve]
    rb_print(K, 'rb_lamp_flame_middle', [(a, b) for a, b in mid] + [(-a, b) for a, b in mid[-2:0:-1]], lambda a, b: tip + RB_VIEW['right'] * a + Z * b + RB_VIEW['back'] * 0.40, rb_flat('flame_yellow'), L_flame, max_edge=0.2)
    return solids


def rb_carbide_set(K, metal, P=RB_CARBIDE):
    tones = {k: rb_rgb(v) for k, v in P['tones'].items()}; hosts = []
    for k, R in enumerate(P['rocks']):
        R = rb_refit(R); R = dict(R, back=tones['dark'], pit_tones=((34, 35, 39), (62, 62, 65)), faces=[(tones[m], outline, dots) for m, outline, dots in R['faces']])
        hosts.append(rb_rock(K, 'rb_carbide_%d' % k, R, k + 1, P['foot']).name)
    W = P['lamp']; x, y = W['at']; scale = W['r'] * RB_ROCK_UNIT; before = set(K.col.objects)
    spot = (RB_VIEW['right'] * (x - 256) + RB_VIEW['up'] * (P['foot'] - y) - RB_VIEW['back'] * (P['foot'] - y) * RB_VIEW['up'].z / RB_VIEW['back'].z) * RB_ROCK_UNIT
    hosts += [ob.name for ob in rb_carbide_lamp(K, W, (4, 5, 6, 7, 2))]      # the ring shares the left lump's label, because only seven are allowed and those two are far apart
    for ob in set(K.col.objects) - before:
        ob.data.transform(Matrix.Translation(spot) @ Matrix.Scale(scale, 4))
    return {'hosts': hosts, 'labels': {'lump_back': 1, 'lump_left': 2, 'lump_right': 3, 'can': 4, 'tank': 5, 'dish': 6, 'flame': 7}, 'P': {'traced_from': 'calcium_carbide.png', 'lamp': W}}
