"""Construction materials, stock metal, and repair goods."""
from math import sin, cos, pi, tau


def block_load(good,t):
    e=MarketGoods(good,24,33)
    supply_paint(e,'brick_red','642f22','a45133','d67c51')
    supply_paint(e,'aggregate','636467','979793','c8c5bc')
    if e.small:
        stock_skid(e)
        for z in range(4):
            for x in range(3):
                for y in range(4):
                    e.block('block',((x-1)*.257,(y-1.5)*.129,.121+z*.094),(.252,.125,.091),t,1,.007)
        for x in [-.254,.254]: e.block('tie',(x,0,.249),(.021,.526,.409),'char',2,.007)
    else:
        for j in range(3):
            y=(j-.5)*.392 if j<2 else 0
            z=.133+.271*(j//2)
            e.block('masonry',(0,y,z),(.934,.386,.266),t,1+j,.021)
            for k in range(52):
                x=.438*sin(k*4.79+j)
                h=z+.112*cos(k*3.41+j)
                r=.004+.006*(k%5)/4
                e.pin('inclusion',(x,y-.194,h),r,.004,('husk' if k%3 else 'umber') if good=='brick' else 'rolled',1+j,'Y',6)
            if good=='brick':
                e.block('frog',(0,y,z+.132),(.623,.198,.008),'umber',1+j,.003)
                e.block('inset',(0,y,z+.136),(.562,.161,.007),'husk',1+j,.002)
            else:
                for k in range(17):
                    e.pin('aggregate',(.373*sin(k*7.3),y-.194,z+.094*cos(k*5)),.008+.009*(k%3),.006,'slate',1+j,'Y',6)
    return e.done('Fired red bricks' if good=='brick' else 'Precast concrete pieces',[1,2,3])


def build_brick(): return block_load('brick','brick_red')
def build_concrete(): return block_load('concrete','aggregate')


def build_glass():
    from random import Random
    rng=Random(415)
    e=MarketGoods('glass',31,13)
    supply_paint(e,'aqua','1b5c65','4babb2','a2eee2')
    supply_paint(e,'bottle','206050','51aaa0','b0f3c9')
    # Colour-sorted, washed chips are distinct from mixed-colour broken glass.
    for j in range(95 if e.small else 43):
        a=j*2.39996
        r=(j/(95 if e.small else 43))**.5
        w=rng.uniform(.071,.137) if e.small else rng.uniform(.103,.218)
        v=Vector((.694*r*cos(a),.536*r*sin(a),(.49 if e.small else .716)*(1-r**1.44)))
        count=rng.randint(4,6)
        section=[Vector((w*rng.uniform(.74,1.31)*cos(t),w*sin(t),0)) for t in [tau*k/count for k in range(count)]]
        before=set(e.k.col.objects)
        label=1+j%12
        e.loft('chip',[[p*f+Vector((0,0,w*h)) for p in section] for f,h in
                        [(.89,0),(1,.17),(.871,.45)]],['aqua','ice','bottle','aqua'][j%4],label)
        if not e.small:
            e.rod(section[0]*.872+Vector((0,0,w*.45)),section[1]*.872+Vector((0,0,w*.45)),.009,'milkwhite',label,6)
        pose=Matrix.Translation(v) @ Matrix.Rotation(a,4,'Z') @ Matrix.Rotation(rng.uniform(-1.14,.626),4,'X')
        for ob in set(e.k.col.objects)-before: ob.data.transform(pose)
    return e.done('Clean blue-green glass cullet with chipped reflective edges',[1,2,3,4])


def build_copper_foil():
    e=MarketGoods('copper_foil',23,38)
    if e.small: stock_skid(e)
    for j in range(2 if e.small else 1):
        r=.119 if e.small else .312
        c=(0,(j-.5)*.261 if e.small else 0,.081+r)
        e.ring('foil',c,(1,0,0),r*.361,r,.643,'amber',1)
        e.ring('tube',c,(1,0,0),r*.271,r*.362,.659,'paper',2)
        for k in range(4): e.ring('seam',(.321,c[1],c[2]),(1,0,0),r*(.45+.14*k),r*(.48+.14*k),.004,'husk',1)
    if e.small:
        for x in [-.203,.203]:
            e.block('tie',(x,0,.173),(.024,.512,.303),'char',3,.009)
        for y in [-.241,0,.241]:
            e.block('chock',(0,y,.114),(.632,.051,.083),'husk',3,.007)
    else:
        for a in (.48,.627,1.331):
            e.rod((-.301,-r*cos(a),.081+r+r*sin(a)),(.302,-r*cos(a),.081+r+r*sin(a)),.008,'pearl',1)
        e.loft('unrolled',[[(x,y,z+d) for x,d in [(-.32,0),(.32,0),(.32,.017),(-.32,.017)]]
                            for y,z in [(0,.083),(-.21,.123),(-.496,.08),(-.649,.129)]],'amber',3)
    return e.done('Copper foil on a paper core')


def build_fuels():
    e=MarketGoods('fuels',20,28)
    e.block('can',(0,0,.461),(.751,.419,.922),'khaki',1,.062)
    for j in [-1,1]:
        e.rod((-.237,-.208,.431+.229*j),(.237,-.208,.431-.229*j),.024,'husk',1)
    e.pipe('handle',[(-.083,0,.898),(-.083,0,1.073),(.29,0,1.073),(.29,0,.901)],.046,'khaki',2)
    e.pin('cap',(-.237,0,.947),.107,.088,'scarlet',3,n=20)
    if not e.small:
        e.block('base seam',(0,0,.056),(.774,.444,.068),'slate',1,.024)
        e.block('lid seam',(0,0,.847),(.774,.444,.042),'slate',1,.019)
        for i in range(14):
            a=tau*i/14
            e.pin('knurl',(-.237+.107*cos(a),.107*sin(a),.945),.008,.066,'amber',3,n=8)
    return e.done('Pressed fuel can with red cap')


def stock_bars(good,t):
    if globals().get('RB_CARGO'): return metal_pack(good,t)
    e=MarketGoods(good,27,34)
    for j in range(3):
        y=(j-.5)*.416 if j<2 else 0
        z=(j//2)*.262
        e.loft('billet',[[(x*s,y+v*s,z+h) for x,v in [(-.604,-.207),(.604,-.207),(.604,.207),(-.604,.207)]] for s,h in [(1,0),(.992,.04),(.83,.256)]],t,1+j)
        for k in range(4):
            e.block('rolling mark',(-.33+k*.034,y,.259),(.015,.146,.008),'char' if good!='pig_iron' else 'rolled',1+j,.003)
        if good=='pig_iron':
            for k in range(33):
                e.pin('pit',(.451*sin(k*4.66),y+.145*cos(k*7.37),.258),.012,.006,'slate',1+j,n=6)
        e.rod((-.488,y-.171,z+.257),(.493,y-.171,z+.257),.009,'pearl' if good=='pig_iron' else 'ice',1+j)
    return e.done(good.replace('_',' ')+' billets',[1,2,3])


def build_iron(): return stock_bars('iron','slate')
def build_steel(): return stock_bars('steel','rolled')
def build_pig_iron(): return stock_bars('pig_iron','char')


def cog(e,p,r,t,i):
    e.ring('gear',p,(0,1,0),r*.329,r,.128,t,i)
    if not e.small:
        for j in range(6):
            at=Vector(p)+Vector((r*.764*sin(j*tau/6),-.067,r*.764*cos(j*tau/6)))
            e.pin('recess',at,.124*r,.013,'char',i,'Y',24)
            e.pin('pin',at+Vector((0,-.009,0)),.064*r,.017,'rolled',i,'Y',6)
    for j in range(12):
        ob=e.block('tooth',(0,0,r),(.244*r,.119,.293*r),t,i,.013)
        ob.data.transform(Matrix.Translation(p) @ Matrix.Rotation(j*tau/12,4,'Y'))
    e.ring('boss',p,(0,1,0),r*.328,r*.536,.186,'slate',i+1)


def spare_set(good,t):
    e=MarketGoods(good,24,23)
    cog(e,(-.184,0,.473),.401,t,1)
    if good=='steel_parts':
        for j in range(3):
            e.pin('rod',(.209+j*.154,-.203,.081),.071,.831,'slate',3+j,'Y')
            e.pin('cap',(.209+j*.154,-.601,.081),.084,.063,'ice',6+j,'Y',6)
    elif good=='iron_parts':
        for j in range(2): e.ring('washer',(.313,-.296,.08+.149*j),(0,0,1),.126,.237,.14,'slate',3+j)
    else: cog(e,(.316,-.236,.309),.271,'husk',3)
    return e.done(good.replace('_',' ')+' spares')


def build_iron_parts(): return spare_set('iron_parts','slate')
def build_steel_parts(): return spare_set('steel_parts','ice')
def build_parts(): return spare_set('parts','navy')


def build_sponge_iron():
    e=MarketGoods('sponge_iron',22,19)
    if e.small:
        stock_skid(e)
        e.block('sided_bin',(0,0,.227),(.789,.499,.328),'khaki',2,.023)
        for j in range(14):
            a=tau*j/14
            e.oval((.302*cos(a),.164*sin(a),.392),(.092,.077,.061),'slate' if j%3 else 'char',3)
        e.oval((0,0,.401),(.272,.141,.108),'slate',4)
    else:
        for j in range(3):
            x=(j-.97)*.377
            z=.291+.337*(j%2)
            e.oval((x,0,z),(.32,.243,.296),'slate',j+1,.474*j)
            for k in range(18):
                a=k*2.4
                r=.057*k**.5
                e.oval((x+r*cos(a),-.232*(1-(r/.311)**2)**.5,z+r*sin(a)),(.026,.018,.022),'char',j+1)
    return e.done('Porous direct reduced iron pieces',[1,2,3])


def hand_tool(good,broken):
    e=MarketGoods(good,15)
    p=Vector((-.451,0,.041))
    v=Vector((.677,0,.983))
    if broken:
        e.rod(p,p+v*.366,.073,'umber',1)
        e.rod(p+v*.494,p+v,.071,'husk',2)
        for k in range(3): e.rod(p+v*.366+Vector((.022*k,0,0)),p+v*.418+Vector((.019*k,0,0)),.017,'paper',1)
    else: e.rod(p,p+v,.076,'husk',1)
    e.rod(p,p+v*.234,.081,'umber',1)
    prior=set(e.k.col.objects)
    t='umber' if broken else 'slate'
    e.block('head',(0,0,0),(.691,.233,.203),t,3,.029)
    e.block('face',(-.332,0,0),(.071,.255,.238),'slate' if broken else 'ice',4,.012)
    if not e.small:
        e.pin('wedge',(0,0,.101),.069,.019,'umber',3,n=16)
    e.layout(prior,p+v,.587,'Y')
    if not e.small:
        for i in range(6):
            a=.016+i*.037
            e.rod(p+a*v,p+(a+.012)*v,.083,'husk',1)
    if e.small: e.layout(set(),(0,0,0),-pi/2,'X')
    return e.done('Broken hammer with split shaft' if broken else 'Steel hand hammer')


def build_basic_tools(): return hand_tool('basic_tools',False)
def build_broken_tools(): return hand_tool('broken_tools',True)


def build_armour():
    e=MarketGoods('armour',18)
    e.loft('cuirass',[[(w*cos(j*tau/32),d*sin(j*tau/32),z) for j in range(32)]
                       for z,w,d in [(0,.381,.176),(.184,.353,.206),(.621,.453,.271),(.858,.391,.211),(1.013,.193,.147)]],'slate',1)
    for s in (-1,1):
        e.oval((.427*s,0,.795),(.219,.246,.261),'ice',2+s,.52*s)
    e.pin('collar',(0,0,1.016),.161,.045,'char',4,n=36)
    e.ring('trim',(0,0,1.044),(0,0,1),.156,.203,.042,'ice',5)
    e.pipe('keel',[(0,-.185,.048),(0,-.226,.317),(0,-.28,.642),(0,-.163,1.011)],.024,'ice',1)
    e.ring('belt',(0,0,.148),(0,0,1),.237,.381,.087,'umber',6).data.transform(Matrix.Diagonal((1,.603,1,1)))
    if not e.small:
        e.block('buckle',(0,-.238,.154),(.152,.045,.111),'husk',7,.015)
        for s in [-1,1]:
            e.pipe('trim',[(s*.072,-.27,.51),(s*.24,-.219,.61),(s*.344,-.171,.746)],.019,'rolled',1)
            for j in range(3):
                e.pin('stud',(s*(.339+j*.079),-.238,.764),.022,.023,'slate',2+s,'Y')
    return e.done('Steel cuirass with paired shoulder plates and belt')


def crossed_axes(good,broken):
    e=MarketGoods(good,17)
    for j in range(2):
        prior=set(e.k.col.objects)
        e.rod((0,0,0),(0,0,.869 if j and broken else 1.23),.056,'umber',1+j)
        e.rod((0,0,.034),(0,0,.307),.064,'husk',1+j)
        e.loft('axe',[[(x,y,z) for x,z in [(-.086,.976),(.144,.946),(.321,.809),(.381,1.042),(.343,1.232),(-.093,1.176)]] for y in [-.093,.093]],'husk' if broken else 'slate',3+j)
        if not e.small:
            e.pipe('edge',[(.317,-.093,.831),(.361,-.094,1.042),(.336,-.093,1.22)],.018,'ice',3+j)
            e.pin('rivet',(.01,-.093,1.068),.03,.015,'char',3+j,'Y',8)
            for k in range(5):
                e.pin('grip',(0,0,.078+.043*k),.066,.014,'umber',1+j)
        e.layout(prior,(-.376+j*.752,.061-j*.131,.061),.65-j*1.3,'Y')
    if e.small: e.layout(set(),(0,0,0),-pi/2,'X')
    return e.done('Pair of crossed axes with damaged handles' if broken else 'Crossed axe heads')


def build_weapons(): return crossed_axes('weapons',False)
def build_broken_weapons(): return crossed_axes('broken_weapons',True)


def build_ranged_weapons():
    e=MarketGoods('ranged_weapons',18)
    e.pipe('bow',[(-.269+.579*sin(j*pi/24),0,.042+j*.056) for j in range(25)],.034,'husk',1)
    e.rod((-.269,0,.042),(-.269,0,1.386),.009,'paper',2)
    e.rod((-.597,-.062,.714),(.493,-.062,.714),.021,'umber',3)
    e.loft('tip',[[(.413,y,.642),(.611,y,.714),(.413,y,.786)] for y in (-.083,-.043)],'slate',4)
    for s in [-1,1]: e.rod((-.567,-.061,.714+.056*s),(-.411,-.061,.714),.024,'scarlet',5)
    if e.small: e.layout(set(),(0,0,0),-pi/2,'X')
    if not e.small:
        for j in range(7):
            e.pin('wrap',(.301-.003*(j-3)**2,0,.591+.039*j),.048,.033,'umber',1)
    return e.done('Wooden bow and red-fletched arrow')
