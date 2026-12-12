"""The alloys: metal stock with a rainbow sheen, and a gold purpose symbol on the right. Each good
uses one picture for all its grades. Defines build_<good>() for each."""
RB_ALLOY_GOODS = {
    'lightweight_alloy': {'revision': 'lightweight_alloy_v2', 'part': 'rb_lightweight_alloy', 'view': 'stock', 'what': 'hollow square section, flat plate and round rod, with a feather'},
    'durable_alloy':     {'revision': 'durable_alloy_v4', 'part': 'rb_durable_alloy', 'view': 'block', 'what': 'hardened steel block and triangular carbide insert, with a flexed arm'},
    'conductive_alloy':  {'revision': 'conductive_alloy_v2', 'part': 'rb_conductive_alloy', 'view': 'bars', 'what': 'copper and grey busbar blanks, and spools of gold-copper and copper wire, with a lightning bolt'},
    'magnetic_core':     {'revision': 'magnetic_core_v1', 'part': 'rb_magnetic_core', 'view': 'cores', 'what': 'cut wound core lying with its legs toward us and closed wound core standing behind it, with a horseshoe magnet'},
    'flexible_alloy':    {'revision': 'flexible_alloy_v2', 'part': 'rb_flexible_alloy', 'view': 'coil', 'what': 'coiled strip with a loose end, bent copper bellows, and a seven-wire strand, with a spring'},
    'high_temperature_alloy': {'revision': 'high_temperature_alloy_v2', 'part': 'rb_high_temperature_alloy', 'view': 'vane', 'what': 'turbine vane on its block and a jet exhaust duct, with a thermometer'},
}


def _alloy_builder(good):
    def build():
        spec = RB_ALLOY_GOODS[good]
        rb_setup(spec['view']); K = Kit(open_collection('ICON_' + good))
        b = globals()[spec['part']](K)
        info = rb_contract(K, b['hosts'], spec['what'], spec['revision'])
        info['dimensions'] = {'part': dict(b['P'])}
        info['stipple']['dark_below'] = 36; info['stipple']['unlit_below'] = 0.2
        return info
    return build


for _good in RB_ALLOY_GOODS:
    globals()['build_' + _good] = _alloy_builder(_good)
