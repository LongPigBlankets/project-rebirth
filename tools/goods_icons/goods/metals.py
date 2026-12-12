"""The plain metals: cast ingots, after their 2D icons. Each good uses one picture for all its grades.
Defines build_<good>() for each."""
RB_METAL_GOODS = {
    'copper': {'revision': 'copper_v2', 'part': 'rb_ingot_pyramid', 'metal': 'metal_copper', 'view': 'ingots', 'what': 'three copper ingots in a pyramid'},
    'zinc':   {'revision': 'zinc_v2', 'part': 'rb_zinc_slabs', 'metal': 'metal_zinc', 'view': 'slabs', 'what': 'two stepped zinc slabs with half-round notches'},
    'titanium': {'revision': 'titanium_v1', 'part': 'rb_titanium_ingots', 'metal': 'metal_titanium', 'view': 'notched', 'what': 'three titanium ingots with square notches, side by side'},
    'lead':   {'revision': 'lead_v2', 'part': 'rb_lead_pieces', 'metal': 'metal_lead', 'view': 'pipe', 'what': 'straight lead slab, a thin uneven plate and a pipe bend'},
    'tin':    {'revision': 'tin_v2', 'part': 'rb_ingot_pyramid', 'metal': 'metal_tin', 'view': 'ingots', 'what': 'three tin ingots in a pyramid', 'options': {'side_light': 0.62}},
    'aluminium': {'revision': 'aluminium_v1', 'part': 'rb_aluminium_stack', 'metal': 'metal_aluminium', 'view': 'crossed', 'what': 'three aluminium ingots across three more, and a billet leaning on them'},
    'silver': {'revision': 'silver_v2', 'part': 'rb_silver_set', 'metal': 'metal_silver', 'view': 'bar', 'what': 'one long silver bar, a spoon and a necklace', 'options': {'glow': (253, 251, 244)}},
    'gold':   {'revision': 'gold_v2', 'part': 'rb_gold_set', 'metal': 'metal_gold', 'view': 'bar', 'what': 'one long gold bar and a gold watch', 'options': {'glow': (253, 247, 219), 'warm': (254, 236, 153), 'side_warm': (252, 184, 34)}},
}


def _metal_builder(good):
    def build():
        spec = RB_METAL_GOODS[good]
        rb_setup(spec['view']); K = Kit(open_collection('ICON_' + good))
        b = globals()[spec['part']](K, spec['metal'], **spec.get('options', {}))
        info = rb_contract(K, b['hosts'], spec['what'], spec['revision'])
        info['dimensions'] = {'part': dict(b['P'])}
        info['stipple']['dark_below'] = 36
        return info
    return build


for _metal in RB_METAL_GOODS:
    globals()['build_' + _metal] = _metal_builder(_metal)
