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


def build_iron():
    from random import Random
    rng=Random(17)
    e=MarketGoods('iron',20,47)
    for tone,colour in [('skin','423634'),('end','685148'),('crown','776865'),
                        ('oxide','914829'),('scale','6c3c2c'),('pit','302928'),
                        ('worn','b38969'),('glint','f1d8bd'),('edge','b77847')]:
        supply_paint(e,tone,colour)
    for j,(x,z) in enumerate([(-.236,0),(.236,0),(0,.276)],1):
        # Sand-cast taper and knocked corners, with a narrow polished shoulder.
        rings=[]
        for h,r in [(0,.214),(.016,.228),(.249,.165),(.272,.146)]:
            l=r+.436
            rings.append([(x+a,b,z+h) for a,b in [(-r+.022,-l),(r-.022,-l),(r,-l+.022),
                (r,l-.022),(r-.022,l),(-r+.022,l),(-r,l-.022),(-r,-l+.022)]])
        bar=e.loft('cast iron',rings,'skin',j)
        for tone in ['end','crown','edge','worn']:
            bar.data.materials.append(e.mat(tone))
        for f in bar.data.polygons:
            n=f.normal
            if n.z>.99: f.material_index=2
            elif n.z>.5: f.material_index=4
            elif n.z<0 or (abs(n.x)>.5 and abs(n.y)>.5): f.material_index=3
            elif n.y<-.9: f.material_index=1
        # Irregular oxidation blooms follow the face taper, concentrated at the foot.
        def fleck(a,b,w,h,point,colour):
            outline=[(a+w*cos(i*tau/9)*rng.uniform(.55,1.1),b+h*sin(i*tau/9)*rng.uniform(.5,1.1)) for i in range(9)]
            e.loft('mill scale',[[point(u,v,d) for u,v in outline] for d in (0,.001)],colour,j)
        for side in [True,False]:
            def face(u,v,d):
                radius=.228-(v-.016)*.063/.233+d
                return (x+radius,u,z+v) if side else (x+u,-.436-radius,z+v)
            span=.523 if side else .117
            for k in range((8 if side else 4) if e.small else (34 if side else 14)):
                a=rng.uniform(-span,span)
                b=.041+.173*rng.random()**2
                tone=rng.choice(['oxide','scale','scale','edge'] if b<.092 else ['pit','scale','end'])
                fleck(a,b,rng.uniform(.006,.061 if side else .027),rng.uniform(.004,.022),face,tone)
        for k in range(3 if e.small else 21):
            fleck(rng.uniform(-.113,.113),rng.uniform(-.52,.52),rng.uniform(.003,.012),rng.uniform(.009,.044),
                  lambda u,v,d:(x+u,v,z+.272+d),rng.choice(['end','crown','worn']))
        if e.small: continue
        for sign in (-1,1):
            e.rod((x+sign*.219,-.656,z+.02),(x+sign*.155,-.59,z+.25),.007,'edge',j)
        e.rod((x+.156,-.56,z+.264),(x+.156,.14,z+.264),.005,'glint',j)
        e.rod((x-.13,-.592,z+.264),(x+.13,-.592,z+.264),.005,'glint',j)
    if e.small:
        # Fit the same one-over-two casting profile on the existing skid.
        for ob in e.k.col.objects:
            ob.data.transform(Matrix.Translation((0,0,.074)) @ Matrix.Rotation(-pi/2,4,'Z') @ Matrix.Scale(.552,4))
        stock_skid(e)
        for x in (-.251,.251):
            e.pipe('tie',[(x,y,z) for y,z in [(-.261,.044),(-.261,.088),(-.219,.232),
                    (-.133,.24),(-.089,.385),(.089,.385),(.133,.24),(.219,.232),(.261,.088),
                    (.261,.044),(-.26,.044)]],.008,'char',1)
    result=e.done('Three tapered iron ingots with oxidised cast surfaces',[1,2,3])
    result['revision']='iron_v3'
    return result


def build_steel():
    if globals().get('RB_CARGO'): return metal_pack('steel','rolled')
    e=MarketGoods('steel',17,28)
    for tone,colour in [('sawn','c8cccd'),('flange','b6babc'),('web','475b70'),
                        ('lip','334358'),('stripe','ece2cd'),('shade','23364b')]:
        supply_paint(e,tone,colour)
    # Continuous rolled sections, with a small radius where each flange meets the web.
    half=[(-.19,0),(.19,0),(.19,.063),(.057,.063),(.043,.067),(.036,.081),
          (.036,.273),(.043,.287),(.057,.291),(.19,.291),(.19,.354),(-.19,.354)]
    profile=half+[(-a,b) for a,b in reversed(half[2:-2])]
    for j,(x,z) in enumerate([(-.217,0),(.217,0),(0,.36)],1):
        beam=e.loft('I section',[[(x+a,y,z+h) for a,h in profile] for y in (-.554,.554)],'sawn',j)
        for tone in ['flange','web','lip','shade']:
            beam.data.materials.append(e.mat(tone))
        for f in beam.data.polygons:
            if abs(f.normal.y)>.9: continue
            if f.normal.z>.9: f.material_index=1
            elif f.normal.z<-.1: f.material_index=4
            elif .08<f.center.z-z<.28: f.material_index=2
            else: f.material_index=3
        # Keep each cut profile distinct from the long web, even at menu size.
        e.loft('cut face',[[(x+a,y,z+h) for a,h in profile] for y in (-.558,-.554)],'sawn',j+3)
        for h in (.063,.354):
            e.block('bright edge',(x+.154,0,z+h+.001),(.041,1.105,.002),'stripe',j)
            e.block('sawn rim',(x,-.559,z+h-.008),(.353,.002,.008),'stripe',j+3)
    result=e.done('Stack of three rolled steel I-beams with bright sawn ends',[1,2,3,4,5,6])
    result['revision']='steel_v3'
    return result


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


def build_basic_tools():
    e=MarketGoods('basic_tools',15)
    p=Vector((-.451,0,.041))
    v=Vector((.677,0,.983))
    e.rod(p,p+v,.076,'husk',1)
    e.rod(p,p+v*.234,.081,'umber',1)
    prior=set(e.k.col.objects)
    e.block('head',(0,0,0),(.691,.233,.203),'slate',3,.029)
    e.block('face',(-.332,0,0),(.071,.255,.238),'ice',4,.012)
    if not e.small:
        e.pin('wedge',(0,0,.101),.069,.019,'umber',3,n=16)
    e.layout(prior,p+v,.587,'Y')
    if not e.small:
        for i in range(6):
            a=.016+i*.037
            e.rod(p+a*v,p+(a+.012)*v,.083,'husk',1)
    if e.small: e.layout(set(),(0,0,0),-pi/2,'X')
    return e.done('Steel hand hammer')


def build_broken_tools():
    e=MarketGoods('broken_tools',0)
    supply_paint(e,'forged','182b3c','43505b','72818a')
    supply_paint(e,'face steel','384352','687a86','9da6aa')
    supply_paint(e,'weather','783a26','a44c2b','be6943')
    supply_paint(e,'wear','edd6ac','f7e0c1','fff0d5')
    supply_paint(e,'oak','8c3d18','ce6519','ff9b25')
    supply_paint(e,'end grain','743111','aa4811','d56917')
    supply_paint(e,'splinter','d98328','ffbf53','ffda90')

    def plate(name,outline,y,depth,tone,label,bevel=0):
        obj=e.loft(name,[[(x,v,z) for x,z in outline] for v in (y,y+depth)],tone,label)
        if bevel:
            bm=bmesh.new()
            bm.from_mesh(obj.data)
            bm.normal_update()
            bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bevel,segments=2,
                            clamp_overlap=True,affect='EDGES')
            bm.to_mesh(obj.data)
            bm.free()
        return obj

    # A fluted screwdriver grip leads into a bent shaft and flared flat tip.
    supply_paint(e,'red resin','791f1d','bd3323','ee5533')
    supply_paint(e,'groove','411c20','772220','a32c1b')
    supply_paint(e,'chrome','526475','94a6af','d5dce0')
    supply_paint(e,'shine','ffb270')
    grip=e.spin((0,0),[(0,0),(.072,0),(.114,.016),(.14,.052),(.15,.112),
            (.148,.238),(.137,.413),(.111,.511),(.105,.547),(.127,.584),
            (.131,.621),(.117,.641),(0,.641)],'red resin',1)
    e.hosts.append(grip.name)
    for k in range(8):
        a=tau*k/8-pi/2
        stick(e,'rubber inset',[(r*cos(a),r*sin(a),z) for r,z in
              [(.131,.053),(.141,.108),(.137,.244),(.125,.407),(.114,.471),(.108,.494)]],
              [.007,.029,.032,.028,.019,.005],'groove',1,sides=12)
    e.pin('ferrule',(0,0,.658),.091,.066,'forged',1,n=32)
    e.ring('collar',(0,0,.689),(0,0,1),.047,.094,.019,'chrome',1)
    e.pipe('grip glint',[(-.05,-.139,.113),(-.05,-.138,.23),(-.048,-.128,.37)],.009,'shine',1)
    e.layout(set(),(.065,-.063,.205),.855,'Y')
    # Roll the shaft through the kink. The blade widens in the plane of
    # the bend and tapers in depth to a worn, squared-off edge.
    path=[(.565,.641),(.888,.922),(1.093,1.101),(1.144,1.138),
          (1.197,1.153),(1.252,1.149),(1.413,1.101)]
    stick(e,'bent shaft',[(x,-.063,z) for x,z in path],[.052]*len(path),'chrome',1,sides=24)
    e.pipe('shaft glint',[(x,-.107,z+.022) for x,z in path],.007,'wear',1)
    blade=e.loft('flat blade',[[(x+.29*w*u,-.063+d*v,1.111-.296*(x-1.38)+w*u)
            for u,v in [(-1,-.7),(-.74,-1),(.74,-1),(1,-.7),(1,.7),(.74,1),(-.74,1),(-1,.7)]]
            for x,w,d in [(1.379,.05,.046),(1.443,.052,.037),(1.517,.084,.022),
                         (1.584,.085,.014),(1.594,.082,.009)]],'face steel',1)
    blade.data.materials.append(e.mat('chrome'))
    for f in blade.data.polygons[2:]:
        if (f.index-2)%8 in (1,2): f.material_index=1
    if e.small:
        # Pitch the shaft so the grip and the bend rest on the deck.
        for ob in e.k.col.objects:
            ob.data.transform(Matrix.Rotation(.1,4,'Z'))
    else:
        # Lay the screwdriver beside the handle. The bend clears the claw
        # and leaves both splintered ends visible at inventory size.
        beside=(Matrix.Translation((.433,0,1.314)) @ Matrix.Rotation(-.607,4,'Y') @
                Matrix.Translation((.641,0,-1.585)) @ Matrix.Rotation(-.855,4,'Y') @
                Matrix.Scale(.88,4) @ Matrix.Translation((-.065,0,-.205)))
        for ob in e.k.col.objects:
            ob.data.transform(beside)

    # Hammer-local coordinates put the eye at the origin and the handle
    # along -Z. Both wooden pieces use the same fractured cross-section.
    head_start=set(e.k.col.objects)
    cheek=plate('hammer cheek',[(-.354,.074),(-.269,.067),(-.206,.095),
            (-.145,.178),(-.113,.187),(.039,.178),(.126,.157),(.242,.094),
            (.214,-.011),(.144,-.068),(.139,-.186),(-.13,-.186),
            (-.162,-.11),(-.243,-.074),(-.361,-.089)],-.099,.196,'forged',2,.007)
    e.hosts.append(cheek.name)
    # Two separate curved tines open to a slot for pulling nails.
    for near in (False,True):
        loops=[]
        for x,z,h in [(.081,.042,.068),(.171,.064,.082),(.276,.049,.071),
                      (.389,.003,.056),(.484,-.064,.041),(.569 if near else .648,-.226 if near else -.177,.012)]:
            y=(-.051 if near else .051)
            z+=-.05 if near else .051
            loops.append([(x,y+.043*v,z+h*u) for u,v in
                         [(1,-.76),(.83,-1),(-.84,-1),(-1,-.8),(-1,.84),(-.78,1),(.75,1),(1,.8)]])
        e.soft_loft('claw',loops,'forged',2,1)
    e.pin('poll',(-.383,0,0),.163,.145,'face steel',2,'X',48)
    e.pin('striking face',(-.46,0,0),.151,.024,'forged',3,'X',48)
    e.ring('polished edge',(-.475,0,0),(1,0,0),.13,.149,.009,'wear',3)
    e.pipe('hammer sheen',[(-.421,-.079,.132),(-.359,-.08,.133),(-.321,-.087,.093),
            (-.22,-.105,.106),(-.125,-.105,.175),(.038,-.105,.166)],.011,'wear',2)
    for j in range(3):
        x,z=[(-.114,.044),(-.041,-.096),(.064,.013)][j]
        plate('oxidation',[(x+.044*cos(a)*(.72+.32*sin(7*a)),
                    z+.029*sin(a)*(.72+.23*cos(5*a))) for a in (tau*k/30 for k in range(30))],
                    -.102,.006,'weather',2)
    # Split ends are cut across a rounded rectangular handle, exposing
    # alternating pale wood and darker recessed grain.
    cracks=[-.038,.046,-.026,.049,-.036,.046,-.028,.051,-.031]
    def shaft(upper):
        tag=4 if upper else 5
        rows=[(-.177,.117,0),(-.244,.119,0),(-.565,.09,0),(-.71,.106,1)] if upper else [
              (-.889,.112,1),(-1.059,.109,0),(-1.283,.136,0),(-1.513,.146,0),(-1.535,.133,0)]
        sections=[]
        for z,w,split in rows:
            face=[]
            for j,crack in enumerate(cracks):
                u=j/4-1
                face.append((w*u,-.091+.041*abs(u)**3,z+split*crack))
            sections.append(face+[(x,-y,t) for x,y,t in reversed(face)])
        # Split the fractured end into strips. Its zigzag cross-section is
        # non-planar and cannot be closed by a single flat polygon.
        timber=e.loft('broken hickory',sections,'oak',tag)
        bm=bmesh.new()
        bm.from_mesh(timber.data)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        base=(len(sections)-1)*18 if upper else 0
        bm.faces.remove(bm.faces[1 if upper else 0])
        for j in range(8):
            face=bm.faces.new([bm.verts[base+k] for k in (j,j+1,16-j,17-j)])
            face.material_index=1
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(timber.data)
        bm.free()
        timber.data.materials.append(e.mat('end grain'))
        timber.data.polygons[0].material_index=1
        for f in timber.data.polygons:
            if abs(f.normal.x)>.62 and abs(f.normal.z)<.4:
                f.material_index=1
        e.hosts.append(timber.name)
        for j in (3,5,7):
            x,y,z=sections[-1 if upper else 0][j-1 if upper else j]
            direction=1 if upper else -1
            plate('splinters',[(x-.02,z+.069*direction),(x,z+.208*direction),(x+.02,z+.051*direction)],
                 y-.014,.014,'splinter',tag)
        for j in range(3):
            x=(j-1)*.061
            z=(-.201 if upper else -1.044)-.047*j
            plate('long grain',[(x-.007,z),(x+.009,z-.079),(x+.016,z-.351)],
                  -.094,.008,'end grain',tag)
    metal=set(e.k.col.objects)-head_start
    shaft(True)
    for ob in set(e.k.col.objects)-head_start:
        # Turn the striking face into view while keeping the splintered
        # edge of the handle broadside. Park both tools flat in cargo.
        yaw=0 if e.small else (.443 if ob in metal else .065)
        # At rest, the poll touches the deck and the handle rests across
        # the screwdriver shaft near the break.
        ob.data.transform(Matrix.Translation((.433,-.039 if e.small else -.198,1.314)) @
                          Matrix.Rotation(-.607,4,'Y') @ Matrix.Rotation(yaw,4,'Z') @
                          Matrix.Rotation(-.148 if e.small else 0,4,'X'))
    before=set(e.k.col.objects)
    shaft(False)
    e.oval((0,0,-1.531),(.132,.084,.027),'end grain',5)
    for ob in set(e.k.col.objects)-before:
        ob.data.transform(Matrix.Translation((.396,.033 if e.small else .166,1.224)) @
                          Matrix.Rotation(-.661,4,'Y') @ Matrix.Rotation(0 if e.small else -.284,4,'X'))
    if e.small:
        e.layout(set(),(0,0,0),.215,'Y')
        e.layout(set(),(0,0,0),-pi/2,'X')
    else:
        # Allow for the wider framing so the gap between the wooden
        # splinters reads about 50% larger in the final 60 px icon.
        e.layout(before,(.069,0,-.099),0)
        e.layout(set(),(0,0,0),.059,'Y')
    return e.done('Snapped claw hammer and a bent flat-head screwdriver',[1,2,4,5])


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
    e=MarketGoods('ranged_weapons',10)
    for key,tones in {
        'walnut':'6b2717 a94216 ce651d','caramel':'e99132','heartwood':'893016',
        'blue steel':'061e31 294358 52738a','scope':'061a2e 1c3447 405c72',
        'steel rim':'7695a5','reflection':'fff0c9','grip':'142636'
    }.items(): supply_paint(e,key,*tones.split())
    # Rounded sections along the walnut silhouette, from heel to fore-end.
    def section(x,lo,hi,w):
        return [(x,w*u,lo+(hi-lo)*v) for u,v in
                [(-.78,0),(.78,0),(1,.18),(1,.82),(.78,1),(-.78,1),(-1,.82),(-1,.18)]]
    stock=[(-.99,-.424,-.069,.061),(-.95,-.42,-.063,.062),(-.65,-.305,-.046,.061),
           (-.60,-.298,-.039,.06),(-.556,-.305,-.043,.056),(-.525,-.298,-.059,.056),
           (-.516,-.254,-.071,.054),(-.493,-.19,-.072,.053),
           (-.45,-.134,-.044,.052),(-.398,-.129,-.03,.053),(-.348,-.136,.002,.06),
           (-.29,-.132,.018,.064),(-.23,-.126,.018,.065),(.25,-.116,.01,.059),
           (.65,-.097,.009,.051),(.716,-.088,.006,.048),(.737,-.067,-.003,.043),
           (.74,-.039,-.012,.034)]
    e.loft('walnut stock',[section(*s) for s in stock],'walnut',1)
    e.loft('heel',[section(-1.036,-.415,-.077,.057),section(-1.022,-.43,-.065,.065),
                   section(-.983,-.427,-.064,.066)],'grip',2)
    e.pin('barrel',(.42,0,.039),.035,1.25,'blue steel',3,'X',32)
    e.pin('receiver',(-.114,0,.04),.051,.355,'steel rim',3,'X',24)
    e.block('sight',(.988,0,.081),(.037,.034,.04),'scope',3,.006)
    for x,w in [(.136,.063),(.572,.055)]:
        e.loft('blued band',[section(x+dx,-.147+x*.063,.067,w+.005) for dx in (-.023,.023)],'scope',4)
    for x in [-.27,-.026]:
        e.block('scope foot',(x,0,.12),(.038,.057,.111),'scope',5,.004)
        e.pin('mount screw',(x,-.036,.109),.009,.013,'reflection',5,'Y')
    for a,b,r in [(-.453,-.32,.064),(-.32,.048,.041),(.048,.196,.072)]:
        r0=r if a<0 else .043
        r1=r if b>0 else .046
        e.loft('scope', [[(x,w*cos(tau*j/32),.186+w*sin(tau*j/32)) for j in range(32)]
                         for x,w in [(a,r0*.9),(a+.009,r0),(b-.009,r1),(b,r1*.95)]],'scope',6)
        if not e.small:
            e.rod((a+.006,-r*.69,.186+r*.72),(b-.006,-r*.69,.186+r*.72),.006,'reflection',6)
    for x in [-.27,-.026]:
        e.pin('scope ring',(x,0,.186),.052,.036,'blue steel',5,'X')
    e.pin('turret',(-.15,0,.243),.047,.048,'blue steel',6)
    e.pin('turret cap',(-.15,0,.269),.04,.006,'steel rim',6)
    e.rod((-.308,-.041,.053),(-.308,-.102,-.089),.016,'blue steel',7)
    e.oval((-.308,-.102,-.089),(.037,.037,.037),'scope',7)
    e.pipe('guard',[(-.286,0,-.111),(-.279,0,-.188),(-.248,0,-.212),
                    (-.166,0,-.212),(-.13,0,-.192),(-.116,0,-.114)],.012,'scope',8)
    e.pipe('trigger',[(-.216,0,-.121),(-.21,0,-.154),(-.19,0,-.177)],.009,'blue steel',8)
    if e.small:
        e.layout(set(),(0,0,0),-pi/2,'X')
    else:
        # Fine grain inlaid on the near side. The end tapers are part of the mesh.
        for path,tone in [
            ([(-.963,-.141),(-.842,-.138),(-.754,-.15),(-.692,-.168),(-.65,-.202),(-.596,-.216),(-.533,-.207)],'caramel'),
            ([(-.966,-.32),(-.884,-.27),(-.79,-.234),(-.756,-.227)],'caramel'),
            ([(-.966,-.268),(-.873,-.235),(-.813,-.199),(-.736,-.192)],'heartwood'),
            ([(-.421,-.078),(-.359,-.062),(-.303,-.03),(-.249,-.027),(-.17,-.034)],'caramel'),
            ([(-.147,-.071),(-.037,-.062),(.06,-.064),(.115,-.04)],'caramel'),
            ([(.165,-.069),(.346,-.047),(.494,-.044),(.534,-.031)],'caramel'),
            ([(.609,-.064),(.667,-.052),(.718,-.029)],'caramel')]:
            e.loft('wood grain',[[(x,y,z+q*width) for y,q in [(-.068,-1),(-.068,1),(-.04,1),(-.04,-1)]]
                for i,(x,z) in enumerate(path) for width in [.001+.008*sin(pi*i/(len(path)-1))]],tone,1)
        e.rod((-.493,-.039,-.072),(-.45,-.039,-.044),.005,'reflection',1)
        e.rod((-.96,-.048,-.068),(-.603,-.048,-.058),.006,'reflection',1)
        e.rod((.078,-.026,.064),(1.031,-.026,.064),.009,'reflection',3)
        e.rod((-.247,-.031,.076),(.07,-.031,.076),.006,'reflection',3)
        e.oval((-.318,-.134,-.078),(.015,.009,.014),'reflection',7)
        for ob in e.k.col.objects:
            ob.data.transform(Matrix.Diagonal((1,1,1.135,1)))
        e.layout(set(),(0,0,0),-.551,'Y')
    result=e.done('Walnut hunting rifle with blue steel barrel and telescopic sight',[1,2,3,4,5,6,7,8])
    result['revision']='ranged_weapons_v3'
    return result
