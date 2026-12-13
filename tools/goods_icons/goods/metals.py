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
    'slag':   {'revision': 'slag_v3', 'part': 'rb_slag', 'metal': 'slag_rock', 'view': 'group', 'what': 'furnace slag with bubble pits and a glassy crust, and two chips'},
    'alloy_scrap': {'revision': 'alloy_scrap_v6', 'part': 'rb_alloy_scrap', 'metal': 'scrap_sheet', 'view': 'scrap', 'what': 'bent sheet with two holes and a torn edge, on part of a broken gear with a fracture between two teeth, and a cut bar'},
    'molybdenum': {'revision': 'molybdenum_v2', 'part': 'rb_molybdenum', 'metal': 'metal_molybdenum', 'view': 'coil', 'what': 'two round molybdenum bars, and a third leaning on both'},
    'tantalum': {'revision': 'tantalum_v2', 'part': 'rb_tantalum', 'metal': 'metal_tantalum', 'view': 'block_low', 'what': 'a tantalum block with two tantalum capacitors on it'},
    'calcium_carbide': {'revision': 'calcium_carbide_v2', 'part': 'rb_carbide_set', 'metal': 'lamp_brass', 'view': 'group', 'what': "three lumps of calcium carbide and a miner's carbide lamp"},
    'nickel': {'revision': 'nickel_v1', 'part': 'rb_nickel', 'metal': 'metal_nickel', 'view': 'rounds', 'what': 'four nickel rounds: two stacked, one in front and one leaning on both'},
    'platinum_group_metals': {'revision': 'platinum_group_metals_v3', 'part': 'rb_pgm_set', 'metal': 'metal_platinum', 'view': 'crucible', 'what': 'a thick-walled platinum crucible with its lid leaning back on it, and a small bar'},
    'lithium': {'revision': 'lithium_v3', 'part': 'rb_lithium', 'metal': 'metal_lithium', 'view': 'billets', 'what': 'three short pink lithium billets: one lying, one upright and a small one in front'},
    'cobalt': {'revision': 'cobalt_v3', 'part': 'rb_cobalt', 'metal': 'metal_cobalt', 'view': 'plates', 'what': 'three stacked cobalt cathode plates, each with a corner cut off'},
    'magnesium': {'revision': 'magnesium_v1', 'part': 'rb_magnesium', 'metal': 'metal_magnesium', 'view': 'turnings', 'what': 'a long magnesium ingot with grain lines, and curled turnings in front of it'},
    'ferromanganese': {'revision': 'ferromanganese_v2', 'part': 'rb_ferromanganese', 'metal': 'metal_ferromanganese', 'view': 'lumps', 'what': 'three rounded lumps of ferromanganese, one lying across the other two'},
    'ferrochrome': {'revision': 'ferrochrome_v2', 'part': 'rb_ferrochrome', 'metal': 'metal_ferrochrome', 'view': 'group', 'what': 'broken lumps of ferrochrome, traced from the 2D icon: a big crag with a slab against it, and two smaller pieces'},
    'silicon': {'revision': 'silicon_v2', 'part': 'rb_silicon', 'metal': 'metal_silicon', 'view': 'group', 'what': 'a broken lump of silicon, traced from the 2D icon'},
    'rare_earths': {'revision': 'rare_earths_v3', 'part': 'rb_rare_earths', 'metal': 'metal_silicon', 'view': 'samples', 'what': 'a green cube, a grey wedge, a blue slab and ivory and pink oxide powder heaps'},
    'tungsten': {'revision': 'tungsten_v1', 'part': 'rb_tungsten', 'metal': 'metal_nickel', 'view': 'rod', 'what': 'four TIG welding electrodes with green tips, fanned out'},
    'tungsten_ore': {'revision': 'tungsten_ore_v1', 'part': 'rb_tungsten', 'metal': 'metal_nickel', 'view': 'crystal_bars', 'options': {'form': 'bars'}, 'what': 'two rough tungsten crystal bars crusted with crystals, some with specks of rainbow heat tint'},
    'sodium_metal': {'revision': 'sodium_metal_v2', 'part': 'rb_sodium_jar', 'metal': 'oil_sodium', 'view': 'front', 'what': 'a block of sodium under oil in a glass jar with a teal cap and an Na band'},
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
