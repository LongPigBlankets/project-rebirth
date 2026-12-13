# The bottle of vegetable oil (Vegetable Oil), after the AI icon: a clear glass bottle with a tall straight body, a
# round shoulder and a short neck under a knurled olive-green screw cap, full of golden oil into the neck, with a cream
# paper label printed with a sunflower (traced off the AI icon: prints_vegetable_oil.json). Built with Vinegar's
# labelled bottle (rb_label_bottle in vinegar_bottles.py). Lengths are in the bottle's diameter (D = 1); the profile is
# (radius, height), read off the AI icon.
RB_OIL_BOTTLE = {
    'at': (0.0, 0.0), 'r': 0.5, 'foot': 0.10,
    'shoulder': ((0.5, 1.27), (0.495, 1.33), (0.487, 1.38), (0.474, 1.42), (0.455, 1.46), (0.429, 1.50), (0.400, 1.55),
                 (0.361, 1.59), (0.311, 1.63), (0.255, 1.68), (0.226, 1.72), (0.216, 1.76), (0.216, 1.84)),
    'lip': ((0.228, 1.86), (0.230, 1.90), (0.218, 1.93), (0.214, 1.95)),
    'cap': (1.93, 2.15, 0.247),
    'level': 1.68, 'label': (0.46, 1.25),
    'liquid': 'oil_veg', 'cap_colour': 'cap_olive', 'glint': 'oil_veg_glint', 'glint_above': 'cream_print',
    'lights': {'above': (24.0, 55.0), 'below': None, 'neck': (25.0, 45.0)},
    'shade': {'liquid': 47.0, 'label': 47.0, 'cap': 24.0},       # where the AI icon's shade starts, in degrees to screen right
    'deep': (28.0, 'oil_veg_deep'), 'edge': (76.0, 'oil_veg_deep'),       # the oil's half-shade, and its darker left edge
    'punt': (0.34, 0.07, 'oil_veg_base'),                        # the raised bottom, seen through the oil
    'foot_band': (0.05, 'oil_veg_deep'),
    'ribs': (28, 'cap_olive_rib'), 'cap_glint': 'cap_olive_glint',
    'wall': 0.006, 'base': 0.006,
}


def rb_vegetable_oil(K, P=RB_OIL_BOTTLE):
    L = {'bottle': 1, 'cap': 2}; hosts = []
    flower = json.loads((RB_PARTS_DIR / 'prints_vegetable_oil.json').read_text())

    def sunflower(at, label):
        rb_toward(rb_print(K, 'rb_oil_petals', [tuple(p) for p in flower['petals']], at(0.002), rb_flat('sunflower_petal'), label, max_edge=0.02), 1.31)
        u, v, r = flower['centre']
        disc = [(u + r * math.cos(2 * math.pi * j / 48), v + r * math.sin(2 * math.pi * j / 48)) for j in range(48)]
        rb_toward(rb_print(K, 'rb_oil_flower_centre', disc, at(0.003), rb_flat('sunflower_centre'), label, max_edge=0.02), 1.32)

    rb_label_bottle(K, 'rb_oil_bottle', P, P['wall'], P['base'], L['bottle'], L['cap'], hosts, sunflower)
    return {'hosts': hosts, 'labels': L, 'P': P}
