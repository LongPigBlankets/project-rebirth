"""Goods in glass: the three-tube rack (families of chemicals), the sample bottle (naphtha and the
oil fractions, told apart by colour from pale to dark) and the beaker (alcohols and Black Water)."""
RB_TUBE_GOODS = {
    'amine':     {'revision': 'amine_v2', 'liquid': 'liquid_straw', 'mark': {'formula': '\u2013NH2'}},
    'aromatics': {'revision': 'aromatics_v2', 'liquid': 'liquid_plum', 'mark': {'ring': True}},
}
RB_SAMPLE_GOODS = {
    'naphtha':            {'revision': 'naphtha_v2', 'liquid': 'oil_naphtha'},
    'light_oil':          {'revision': 'light_oil_v2', 'liquid': 'oil_light'},
    'medium_oil_fraction': {'revision': 'medium_oil_fraction_v2', 'liquid': 'oil_medium', 'dots_dark_below': 36},
    'heavy_oil_fraction': {'revision': 'heavy_oil_fraction_v2', 'liquid': 'oil_heavy'},
}
RB_BEAKER_GOODS = {
    'ethanol':     {'revision': 'ethanol_v2', 'liquid': 'liquid_aqua', 'scale': True},
    'methanol':    {'revision': 'methanol_v2', 'liquid': 'liquid_lavender', 'scale': True},
    'black_water': {'revision': 'black_water_v1', 'liquid': 'liquid_black', 'sediment': True, 'level': 0.76},
}


def _glass_builder(good, spec, part, description, view):
    def build():
        rb_setup(view); K = Kit(open_collection('ICON_' + good))
        b = part(K, **{k: v for k, v in spec.items() if k not in ('revision', 'dots_dark_below')})
        info = rb_contract(K, b['hosts'], '%s, %s' % (description, spec['liquid']), spec['revision'])
        info['dimensions'] = {'part': dict(b['P'])}
        if 'dots_dark_below' in spec:
            info['stipple']['dark_below'] = spec['dots_dark_below']
        return info
    return build


for _good, _spec in RB_TUBE_GOODS.items():
    globals()['build_' + _good] = _glass_builder(_good, _spec, rb_tube_rack, 'three stoppered tubes in a rack with a label plate', 'front')
for _good, _spec in RB_SAMPLE_GOODS.items():
    globals()['build_' + _good] = _glass_builder(_good, _spec, rb_sample_bottle, 'glass sample bottle with a ribbed cap', 'raised')
for _good, _spec in RB_BEAKER_GOODS.items():
    globals()['build_' + _good] = _glass_builder(_good, _spec, rb_beaker, 'glass beaker with a spout', 'front')
