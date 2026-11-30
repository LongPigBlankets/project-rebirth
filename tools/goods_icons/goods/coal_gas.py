"""Coal Gas (`coal_gas`): the shared squat gas bottle (the butane canister's form) in black
enamel with dark grey rings, collar and foot, and the cream flame mark. Head on."""
COAL_GAS_REVISION = 'coal_gas_v24'
COAL_GAS_FLAME = (0.30, 0.537)        # the flame's height (D = 1) and its centre height on the wall


def build_coal_gas(view='front', name='coal_gas'):
    rb_setup(view); K = Kit(open_collection('ICON_' + name))
    b = rb_gas_bottle(K, body='enamel_black', band='steel_dark', guard='steel_dark', foot='steel_dark', valve='steel')
    h, cz = COAL_GAS_FLAME
    rb_print(K, 'coal_gas_flame', rb_symbol('flame', h), rb_wrap(b['R'] + 0.006, cz), rb_flat('cream_print'), b['labels']['body'])
    info = rb_contract(K, b['hosts'], 'black enamel gas bottle: foot ring with two slots, domed shell, two raised dark grey rings, '
                       'dark grey one-piece collar with a front gap, an outward lip and three hand holes, steel valve with a hexagon nut and a ridged cap, '
                       'cream flame mark', COAL_GAS_REVISION)
    info['dimensions'] = {'bottle': dict(b['P']), 'flame': COAL_GAS_FLAME}
    return info
