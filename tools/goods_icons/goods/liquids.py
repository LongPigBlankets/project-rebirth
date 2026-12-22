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
    'brine': {'revision': 'brine_v1', 'part': 'rb_droplets', 'view': 'front',
              'args': {'palettes': {'front': [(102,174,212),(163,222,248),(211,242,252)],
                                    'right': [(167,191,210),(232,239,240),(255,255,252)]}},
              'what': 'Three drops fading from water blue through pale blue to salt white'},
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


def cargo_vegetable_oil():
    """The lit game mesh has one opaque surface. Colour the oil up to its meniscus
    on the outside of the glass, leaving a clear neck and the original sunflower print."""
    e=MarketGoods('vegetable_oil',20)
    spec=RB_OIL_BOTTLE
    level=spec['level']
    low,high=spec['label']
    colours={'heel':'9e4a09','amber':'f59304','honey':'ffb30b','glint':'ffde69',
             'label':'ffefbc','rim':'bc5e04','clear':'e4dec5','olive':'747127','rib':'aca644'}
    for key,colour in colours.items(): supply_paint(e,key,colour)
    profile=[(.411,0),(.459,.014),(.496,.055),(.50,.10),(.50,low),(.506,low),
             (.506,high),(.50,high)]+list(spec['shoulder'])+list(spec['lip'])
    # A narrow amber band just under the air gap survives the distant view.
    profile.insert(profile.index((.255,level)),(.277,level-.023))
    body=e.loft('oil glass',[[(r*cos(i*tau/40),r*sin(i*tau/40),z) for i in range(40)]
                              for r,z in profile],'heel',1)
    for key in list(colours)[1:]: body.data.materials.append(e.mat(key))
    for face in body.data.polygons:
        z=face.center.z
        a=math.atan2(face.center.x,-face.center.y)%pi
        if z<.058: tone='heel'
        elif low<=z<=high: tone='label'
        elif z>=level: tone='clear'
        elif z>=level-.023: tone='rim'
        elif 2.40<a<2.62: tone='glint'
        else: tone='honey' if a>1.5 else 'amber'
        face.material_index=list(colours).index(tone)
        face.use_smooth=abs(face.normal.z)<.97
    flower=json.loads((RB_PARTS_DIR/'prints_vegetable_oil.json').read_text())
    rb_print(e.k,'sunflower',[tuple(p) for p in flower['petals']],rb_wrap(.512,0),
             rb_flat('sunflower_petal'),1,max_edge=.07)
    u,v,r=flower['centre']
    disc=[(u+r*cos(tau*j/32),v+r*sin(tau*j/32)) for j in range(32)]
    rb_print(e.k,'seed head',disc,rb_wrap(.521,0),rb_flat('sunflower_centre'),1,max_edge=.05)
    a,b,r=spec['cap']
    e.pin('cap',(0,0,(a+b)/2),r,b-a,'olive',2,n=32)
    for i in range(20):
        t=tau*i/20
        e.pin('grip',(r*cos(t),r*sin(t),(a+b)/2),.009,b-a-.038,'rib',2,n=6)
    return e.done('Sunflower oil with amber fill and glass neck')
