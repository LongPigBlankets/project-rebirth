"""Goods in the plastic canister, the steel drum and the ISO frame tank."""
RB_CONTAINER_GOODS = {     # revision, part, view, settings
    'acid':           ('acid_v4', 'rb_can', 'turned', dict(body='plastic_ivory', cap='cap_red', mark={'corrosive': True}, dots_dark_below=36)),
    'ammonia_liquor': ('ammonia_liquor_v3', 'rb_can', 'turned', dict(body='plastic_sage', cap='steel_dark', mark={'formula': 'NH4OH'})),
    'formaldehyde':   ('formaldehyde_v3', 'rb_can', 'turned', dict(body='plastic_amber', cap='steel_dark', mark={'formula': 'CH2O'})),
    'crude_oil':      ('crude_oil_v3', 'rb_drum', 'raised', dict(body='drum_red', band='cream', drop=('crude_brown', 'cream_print'),
                                                                puddle=('crude_brown', 'crude_edge', 'crude_sheen'), seed=1, dots_dark_below=36)),
    'sour_water':     ('sour_water_v3', 'rb_drum', 'raised', dict(body='drum_slate', band='label_navy', drop=('milky_white', 'milky_edge'),
                                                                 puddle=('milky_white', 'milky_edge', 'milky_sheen'), rust=True, seed=2)),
    'methane':        ('methane_v2', 'rb_iso_tank', 'container', dict(body='enamel_wine', formula='CH4', dots_dark_below=36)),
}

# Barrels that goods travel in when their icon shows something else (owner, 2026-11-30). Naphtha and
# the oil fractions keep the sample bottle as their icon; in the world each is a barrel in its own
# colour, with a cream label and a droplet in that colour (Naphtha's is pale, so it has a navy
# outline). The beaker goods travel in barrels like Sour Water's (rusty slate, white droplet) with a
# wraparound strip in their own colour; on Ethanol's light blue the droplet has the navy outline too.
# The prop takes the good's name; `<good>_barrel` also renders the barrel as an icon, for review.
RB_SHIPPING_BARRELS = {
    'naphtha':            ('naphtha_barrel_v1', 'rb_drum', 'raised', dict(body='oil_naphtha', band='cream', drop=('oil_naphtha_print', 'cream_print'), outline='ink_print')),
    'light_oil':          ('light_oil_barrel_v1', 'rb_drum', 'raised', dict(body='oil_light', band='cream', drop=('oil_light_print', 'cream_print'))),
    'medium_oil_fraction': ('medium_oil_fraction_barrel_v1', 'rb_drum', 'raised', dict(body='oil_medium', band='cream', drop=('oil_medium_print', 'cream_print'), dots_dark_below=36)),
    'heavy_oil_fraction': ('heavy_oil_fraction_barrel_v1', 'rb_drum', 'raised', dict(body='oil_heavy', band='cream', drop=('oil_heavy_print', 'cream_print'))),
    'ethanol':            ('ethanol_barrel_v1', 'rb_drum', 'raised', dict(body='drum_slate', band='label_light_blue', drop=('milky_white', 'milky_edge'), outline='ink_print', rust=True)),
    'methanol':           ('methanol_barrel_v1', 'rb_drum', 'raised', dict(body='drum_slate', band='label_pink_purple', drop=('milky_white', 'milky_edge'), rust=True)),
    'black_water':        ('black_water_barrel_v1', 'rb_drum', 'raised', dict(body='drum_slate', band='label_black', drop=('milky_white', 'milky_edge'), rust=True)),
}

# Goods that travel in a caged 1000 litre plastic cube, an IBC tote (owner, 2026-11-30): a white top, a
# metal cage, and the liquid's colour showing through the sides. One to a pickup. Props only, no icon.
RB_SHIPPING_CUBES = {
    'amine':     dict(liquid=('cube_yellow', 'cube_yellow_line')),
    'aromatics': dict(liquid=('cube_purple', 'cube_purple_line')),
}

# Goods that travel in the shared gas bottle when their icon shows something else (owner,
# 2026-11-30). Methane's icon is its ISO tank, which is also its prop for bulk loads
# (methane_iso_tank); on a pickup it is ten bottles in the same wine red. Olefins' icon is its
# storage sphere; all of them are gases at room temperature and 1 atm, so they are bottled too, in
# the sphere's aqua with its mark. Every gas will travel in an ISO tank by truck or train, once
# the game has them; the pickup takes bottles. Props only, no icon.
RB_SHIPPING_BOTTLES = {
    'methane': {'colours': dict(RB_BOTTLE_DARK_TRIM, body='enamel_wine'), 'mark': {'formula': 'CH4'}},
    'olefins': {'colours': dict(RB_BOTTLE_DARK_TRIM, body='enamel_aqua'), 'mark': {'olefin': True}},
}


def _container_builder(good, view=None, name=None, table=RB_CONTAINER_GOODS):
    def build():
        revision, part, own_view, spec = table[good]
        rb_setup(view or own_view); K = Kit(open_collection('ICON_' + (name or good)))
        b = globals()[part](K, **{k: v for k, v in spec.items() if k != 'dots_dark_below'})
        info = rb_contract(K, b['hosts'], '%s: %s' % (part, spec), revision)
        info['dimensions'] = {'part': dict(b['P'])}
        if 'dots_dark_below' in spec:
            info['stipple']['dark_below'] = spec['dots_dark_below']
        return info
    return build


for _good in RB_CONTAINER_GOODS:
    globals()['build_' + _good] = _container_builder(_good)
for _good in RB_SHIPPING_BARRELS:
    globals()['build_%s_barrel' % _good] = _container_builder(_good, name=_good + '_barrel', table=RB_SHIPPING_BARRELS)
