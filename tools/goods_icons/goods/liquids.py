"""The liquids: fuels in cans, heavy oils, food and drink. Each after its approved AI icon, made physically real.
Defines build_<good>() for each."""
RB_LIQUID_GOODS = {
    'diesel': {'revision': 'diesel_v2', 'part': 'rb_jerrycan', 'args': {'paint': 'enamel_yellow'}, 'view': 'jerrycan',
               'what': 'a yellow jerry can with one handle, a screw cap on its cut-off corner and a pressed X round a square'},
    'solvent': {'revision': 'solvent_v1', 'part': 'rb_tin', 'args': {'paint': 'tin_teal'}, 'view': 'tin',
                'what': 'a dark teal rectangular tin with gold seams, a gold screw cap, and a cream label with a drop over a wiping stroke'},
    'tar': {'revision': 'tar_v1', 'part': 'rb_tar_bucket', 'args': {}, 'view': 'bucket',
            'what': 'a galvanised bucket full of tar, tar run over the rim and down its side, its handle resting against it, and a blob of tar beside it'},
    'vacuum_residue': {'revision': 'vacuum_residue_v1', 'part': 'rb_saucepan', 'args': {}, 'view': 'pan',
                       'what': 'a dark steel saucepan with a long holed handle, full to the brim of thick brown residue, a heavy lobe of it slumped over the lip'},
    'oil_waste': {'revision': 'oil_waste_v1', 'part': 'rb_drain_pan', 'args': {}, 'view': 'tray',
                  'what': 'a blue steel oil drain pan with a V notch and pressed slots, holding dark used oil with an amber sheen'},
    'lubricant': {'revision': 'lubricant_v1', 'part': 'rb_oil_can', 'args': {}, 'view': 'raised',
                  'what': 'a green pump oiler with a brass collar, pump and long spout, tipped to pour a thin stream of oil'},
    'milk': {'revision': 'milk_v1', 'part': 'rb_milk_bottle', 'args': {}, 'view': 'front',
             'what': 'a glass milk bottle with a blue crimped cap, full of milk, and a tumbler of milk in front of it'},
    'vinegar': {'revision': 'vinegar_v1', 'part': 'rb_vinegar_bottles', 'args': {}, 'view': 'front',
                'what': 'a tall bottle of red wine vinegar with a grape label and a round bottle of cider vinegar with an apple label in front of it'},
    'vegetable_oil': {'revision': 'vegetable_oil_v1', 'part': 'rb_vegetable_oil', 'args': {}, 'view': 'front',
                      'what': 'a clear glass bottle of golden vegetable oil with a knurled olive cap and a sunflower label'},
    'carbonated_beverage': {'revision': 'carbonated_beverage_v1', 'part': 'rb_soda', 'args': {}, 'view': 'front',
                            'what': 'a stubby glass bottle of orange soda and a taller one of clear soda, both under crown caps, and a red drinks can with a cream band in front'},
    'beer': {'revision': 'beer_v2', 'part': 'rb_beer', 'args': {}, 'view': 'front',
             'what': 'a green drinks can, opened, behind a panelled glass mug of beer with a thick base and a handle, its head of foam mounding over the rim'},
    'wine': {'revision': 'wine_v1', 'part': 'rb_wine', 'args': {}, 'view': 'front',
             'what': 'a green wine bottle with a red foil capsule and a plain cream label, and a stemmed glass of red wine standing in front of it to the right'},
    'water': {'revision': 'water_v1', 'part': 'rb_droplets', 'args': {}, 'view': 'front',
              'what': 'three water droplets, a big one in front and two smaller ones behind it to either side'},
    'bottled_water': {'revision': 'bottled_water_v2', 'part': 'rb_water_bottle', 'args': {}, 'view': 'front',
                      'what': 'a large ringed water-cooler bottle of clear pale blue plastic, full of water into the shoulder, under a blue cap'},
    'ultrapure_water': {'revision': 'ultrapure_water_v1', 'part': 'rb_wash_bottle', 'args': {}, 'view': 'front',
                        'what': 'a laboratory wash bottle of frosted white plastic, half full of clear water, a blue screw cap and a bent spout'},
    'hot_water': {'revision': 'hot_water_v2', 'part': 'rb_radiator', 'args': {}, 'view': 'front',
                  'what': 'a cream cast-iron column radiator of seven sections on two feet, a brass valve with a red handwheel, three orange heat lines rising'},
    'kerosene': {'revision': 'kerosene_v1', 'part': 'rb_safety_can', 'args': {'paint': 'enamel_cobalt'}, 'view': 'raised',
                 'what': 'a blue round steel safety can with a domed top, one handle, a spout whose yellow lever opens its lid, and a flame label'},
}


def _liquid_builder(good):
    def build():
        spec = RB_LIQUID_GOODS[good]
        rb_setup(spec['view']); K = Kit(open_collection('ICON_' + good))
        b = globals()[spec['part']](K, **spec['args'])
        info = rb_contract(K, b['hosts'], spec['what'], spec['revision'])
        info['dimensions'] = {'part': dict(b['P'])}
        info['stipple']['dark_below'] = 36
        return info
    return build


for _liquid in RB_LIQUID_GOODS:
    globals()['build_' + _liquid] = _liquid_builder(_liquid)
