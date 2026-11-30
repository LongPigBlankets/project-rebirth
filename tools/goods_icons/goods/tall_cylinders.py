"""The goods in the tall gas cylinder. Their colours and marks are in RB_CYLINDER_GOODS
(parts/tall_cylinders.py), which the game export reads too. Defines build_<good>() for each."""


def _cylinder_builder(good):
    def build():
        spec = RB_CYLINDER_GOODS[good]
        rb_setup('front'); K = Kit(open_collection('ICON_' + good))
        b = rb_tall_cylinder(K, **{k: v for k, v in spec.items() if k not in ('revision', 'dots_dark_below')})
        info = rb_contract(K, b['hosts'], 'tall gas cylinder, %s, marked %s' % (' under '.join(spec[k] for k in ('body', 'top') if k in spec), spec['formula']), spec['revision'])
        info['dimensions'] = {'part': dict(b['P'])}
        if 'dots_dark_below' in spec:
            info['stipple']['dark_below'] = spec['dots_dark_below']
        return info
    return build


for _good in RB_CYLINDER_GOODS:
    globals()['build_' + _good] = _cylinder_builder(_good)


def build_air_gas():
    """Air & Noble Gases: compressed air and the six noble gases in one icon."""
    rb_setup('group'); K = Kit(open_collection('ICON_air_gas'))
    b = rb_air_group(K)
    info = rb_contract(K, b['hosts'], 'seven tall gas cylinders in rows of two, three and two: ' + ', '.join(gas for row in RB_AIR_GROUP['rows'] for gas in row), RB_AIR_GROUP['revision'])
    info['dimensions'] = {'part': dict(b['P']), 'group': dict(b['A'])}
    info['stipple']['dark_below'] = 36
    return info
