"""Metre-scale packaging for existing icons. Keep these out of icon builds."""


def utility_drum(good):
    e=MarketGoods(good,21)
    hot=good=='hot_water'
    paint='ice' if hot else 'navy'
    marking='scarlet' if hot else 'sky'
    e.pin('shell',(0,0,.391),.245,.767,paint,1,n=40)
    for z in [.019,.271,.52,.769]:
        e.ring('rib',(0,0,z),(0,0,1),.223,.253,.033,'slate',2)
    e.pin('bung',(.131,0,.792),.046,.038,'slate',3,n=12)
    e.pin('lid',(0,0,.781),.096,.016,marking,4,n=32)
    e.pin('stripe',(0,0,.391),.247,.144,marking,4,n=40)
    if hot:
        for j in range(3):
            e.pipe('heat',[(.031*(j-1)+.007*sin(i*.8),-.047+i*.011,.794) for i in range(10)],.005,'paper',4)
    else:
        e.oval((0,0,.793),(.032,.055,.004),'paper',4)
    return e.done('Insulated hot-water drum' if hot else 'Water drum with blue lid')


def cargo_water(): return utility_drum('water')
def cargo_hot_water(): return utility_drum('hot_water')


def dry_pack(good,base,ink):
    e=Staple(good,0,18)
    for key,tones in {"khaki":"324315 677937 90af55","ice":"7c929b aec6ce ebf3fe","paper":"bf7c70 efaaa1 ffe9de","scarlet":"682327 a83929 fa4030"}.items():
        supply_paint(e,key,*tones.split())
    e.sack(.129,ink,wheat=False)
    for ob in list(e.k.col.objects):
        if ob.name.startswith(('burlap','tuck','fold','weave')):
            ob.data.materials[0]=e.mat(base)
    if good=='fertiliser':
        for s in [-1,1]:
            e.oval('leaf',(.023*s,0,.133),(.029,.017,.003),ink,4)
        e.block('stem',(0,-.017,.133),(.007,.052,.003),ink,4)
    else:
        for j in [-1,0,1]:
            e.block('mineral',(j*.038,.012 if not j else -.013,.134),(.031,.035,.004),ink,4)
    return e.finish(good+' sealed mineral sack')


def cargo_fertiliser(): return dry_pack('fertiliser','khaki','enamel_teal')
def cargo_flux(): return dry_pack('flux','jute','enamel_brown')
def cargo_lime(): return dry_pack('lime','rice_white','denim')
def cargo_industrial_salt(): return dry_pack('industrial_salt','ice','enamel_teal')
def cargo_lithium_salt(): return dry_pack('lithium_salt','paper','scarlet')
def cargo_mineral_salts(): return dry_pack('mineral_salts','denim','enamel_gold')


def stock_skid(e):
    for x in [-.326,0,.326]:
        e.block('runner',(x,0,.026),(.067,.532,.052),'husk',1,.004)
    for j in range(6):
        e.block('slat',(0,(j-2.5)*.09,.061),(.813,.084,.026),'pearl',1,.003)


def metal_pack(good,t):
    e=MarketGoods(good,18,32)
    stock_skid(e)
    if good=='tungsten':
        for j in range(3):
            for k in range(8):
                y,z=(k-3.5)*.06,.104+j*.058
                e.rod((-.35,y,z),(.34,y,z),.029,t,2,12)
                e.rod((.34,y,z),(.397,y,z),.029,'leaf',2,12)
        top=.249
    else:
        for j in range(3):
            for k in range(3):
                e.block('ingot',(0,(k-1)*.168,.127+j*.104),(.74,.165,.102),t,2,.011)
        top=.39
    for x in [-.231,.231]:
        e.block('tie',(x,0,top*.5+.027),(.027,.53,top-.043),'char',3,.008)
    return e.done('Band-secured metal stock on timber runners')


def cargo_tantalum(): return metal_pack('tantalum','slate')
def cargo_tungsten(): return metal_pack('tungsten','ice')
