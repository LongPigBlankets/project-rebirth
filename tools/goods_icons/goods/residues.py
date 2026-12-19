"""Use the palettes and fracture types of the existing loose freight models."""
from math import tau, sin, cos, pi
from random import Random


def fossil_palette(e):
    # Narrow midtone range keeps the stone dark. Reserve silver for split faces.
    for name,colour in [('jet','101926'),('band','242b38'),('face','374050'),('flake','526177'),
                        ('metal','89909c'),('shale','36343b'),('dust','605c60'),('spark','ffebc5')]:
        supply_paint(e,name,colour)


def cleaved_coal(e,centre,scale,label,thermal):
    """Jagged inclined bedding planes with short reflective splinters."""
    rng=Random(14+label)
    shape=[(-.93,.045),(-1,.214),(-.81,.354),(-.849,.5),(-.494,.742),(-.406,.86),
           (-.127,.937),(.192,1.169),(.488,1.111),(.567,.986),(.798,.846),
           (.834,.708),(.984,.491),(.858,.298),(.603,.086),(.177,0),(-.44,.016)]
    x,y,z=centre
    w,d,h=scale
    def point(u,v,dy):
        return (x+u*w,y+dy*d,z+v*h)
    rings=[]
    for dy,f in [(-.69,.61),(-.486,.896),(-.095,1),(.463,.897),(.693,.59)]:
        rings.append([point(u*f+.068*dy+rng.uniform(-.025,.025),
                  v*f+(1-f)*.442+rng.uniform(-.013,.018),dy) for u,v in shape])
    rock=e.loft('fracture',rings,'jet',label)
    for key in ['band','face','flake','metal','shale','dust']: rock.data.materials.append(e.mat(key))
    for face in rock.data.polygons:
        n=face.normal
        shade=n.z*.77-n.x*.5
        if shade>.746: face.material_index=rng.choice((2,3,3,4) if thermal else (3,6,6,4))
        elif shade>.25: face.material_index=rng.choice((1,2,2,3) if thermal else (1,2,5,6))
        elif shade>-.22: face.material_index=rng.choice((0,0,1))
    def vein(coords,tone,dy):
        fleet_panel(e,'split face',[point(u,v,dy) for u,v in coords],(0,d*.029,0),tone,label)
    if thermal:
        vein([(-.584,.429),(-.356,.653),(.009,.727),(.44,.811),(-.186,.532)],'flake',-.698)
        vein([(-.51,.471),(-.354,.647),(-.088,.709),(-.276,.626)],'spark',-.707)
        vein([(-.323,.292),(.53,.652),(.344,.436)],'band',-.706)
        vein([(-.575,.449),(.345,.766),(.207,.647)],'face',-.71)
    else:
        for i in range(3):
            a=-.63+i*.089
            b=.24+i*.155
            vein([(a,b),(a+.218,b+.13),(a+.316,b+.107),(a+.567,b+.254),(a+.971,b+.27),
                  (a+.502,b+.145),(a+.397,b+.067),(a+.242,b+.093)],('flake','metal','metal')[i],-.702)
        vein([(-.426,.568),(-.117,.733),(.082,.776),(-.17,.649)],'flake',-.709)
    # A raised split across the crown rather than loose sparkling particles.
    fleet_panel(e,'crown',[(Vector(rings[j][k])+Vector((0,-.004,.008))) for j,k in
                ((1,4),(2,7),(2,8),(1,6))],(0,0,-.031*h),'spark' if thermal else 'metal',label)


def mineral_recolour(good, source, palette, description):
    """Keep the approved mineral mesh, camera and UV-mapped facet masks intact."""
    e=MarketGoods(good,48,47)
    path=RB_ROOT.parents[1]/'art_source'/'goods_icons'/'kit'/'loose'/(source+'.blend')
    with bpy.data.libraries.load(str(path)) as (data, icons):
        icons.objects=[name for name in data.objects if not name.startswith('Icon camera')]
    labels=[]
    for label,ob in enumerate(icons.objects,1):
        if ob.type!='MESH': continue
        e.k.col.objects.link(ob)
        ob.data.transform(ob.matrix_basis)
        ob.matrix_basis=Matrix.Identity(4)
        e.part(ob,label,True)
        labels.append(label)
        table=ob.data.materials[0].node_tree.nodes['Image Texture.001'].image
    # Each row controls a facet group, with four lighting columns.
    for i,colours in enumerate(palette):
        for j,key in enumerate(colours.split() if ' ' in colours else [colours]*4):
            start=4*(i*4+j)
            table.pixels[start:start+4]=[v/255 for v in bytes.fromhex(key)]+[1.]
    table.update()
    table.pack()
    return goods_finish(e,description,labels)


def build_coal():
    return mineral_recolour('coal','hematite',[
        'c7cdd0 424c59 28303b 181e29','acb8c3','384454','28313e','171f2a',
        '596577','727e8b','3b424c','272c37','131923'],
        'Metallurgical coal with silver shale seams')


def build_fuel_coal():
    e=MarketGoods('fuel_coal',14,5)
    fossil_palette(e)
    cleaved_coal(e,(-.12,.115,.02),(.771,.743,.979),1,True)
    cleaved_coal(e,(-.55,-.46,0),(.361,.308,.348),2,True)
    cleaved_coal(e,(.256,-.532,0),(.432,.333,.305),3,True)
    supply_paint(e,'fire','ff9216')
    supply_paint(e,'core','c25215')
    # Two curved tongues, in the icon only. Coal in a vehicle is unlit.
    for j,pts in enumerate([[(.80,.536),(.583,.79),(.845,.891),(.761,1.167),
                              (.963,.962),(.978,.88),(.905,.765),(1.02,.789),(.963,.612)],
                            [(.807,.546),(.683,.706),(.795,.79),(.862,.923),
                              (.918,.826),(.825,.74),(.855,.716),(.961,.75),(.918,.613)]]):
        for _ in range(3):
            pts=[(.75*x+.25*u,.75*z+.25*v) for a,b in zip(pts,pts[1:]+pts[:1])
                 for (x,z),(u,v) in ((a,b),(b,a))]
        fleet_panel(e,'flame',[(x,-.04*j,z) for x,z in pts],(0,.027,0),'fire' if j==0 else 'core',4)
    return goods_finish(e,'Fuel coal with blue-black cleavage and orange flame',[1,2])


def build_coke():
    return mineral_recolour('coke','sulfur',[
        'd3c7ad 4e4c50 38373e 232630','bcb6ad','4c4b51','646067',
        '413f46','35343b','242531','141923'],
        'Four charcoal-grey petroleum coke chunks')


def build_charcoal():
    e=MarketGoods('charcoal',29,25)
    for j in range(5):
        prior=set(e.k.col.objects)
        outline=[(-.133,0),(.128,0),(.142,.172),(.096,.238),(.061,.153),(.047,.239),(-.043,.234),(-.066,.164),(-.071,.22),(-.138,.181)]
        e.loft('split',[[(x,y,z) for y,z in outline] for x in [-.478,.478]],'char',j+1)
        for k in range(3):
            e.pipe('grain',[(-.417+i*.051,-.133,.049+.058*k+.013*sin(i*.92+k)) for i in range(17)],.005,'slate',j+1)
        e.pipe('ash',[(-.419,.098,.235),(-.274,.092,.248),(.118,.099,.235)],.009,'slate',j+1)
        e.layout(prior,(.057*sin(j),(.326*(j-1)) if j<3 else .321*(j-3.5),.247*(j//3)),.119*cos(j*4))
    return e.done('Ash tipped charcoal splits',[1,2,4])


def porous_ore(good,t,n):
    e=MarketGoods(good,25)
    rng=Random(321)
    supply_paint(e,'oxide','5d2e23','9a4b27','df8346')
    if good=='coke' and not e.small:
        supply_paint(e,'anthracite','121421','29303e','565665')
        t='anthracite'
        supply_paint(e,'pore','090b12','131520','191b27')
    for j,(x,y,z,r) in enumerate([(0,.21,0,.568),(-.311,-.29,0,.341),(.299,-.34,0,.304)]):
        rings=[]
        for h,f in [(0,.817),(.473,1),(1.029,.808),(1.388,.487),(1.519,.233)]:
            rings.append([(x+r*(f*cos(a)+h*.085),y+.806*r*f*sin(a),z+r*h*rng.uniform(.859,1.066)) for k in range(12) for a in [k*tau/12+rng.uniform(-.11,.11)]])
        e.loft('nodules',rings,t,1+j)
        if not e.small:
            edge='rolled' if good=='coke' else 'husk'
            # Short broken ridges follow the faces without striping the whole rock.
            for k in [7,9,10]:
                h=2+k%2
                a,b=Vector(rings[h][k]),Vector(rings[h][k+1])
                e.rod(a.lerp(b,.05),a.lerp(b,.69),.008,edge,1+j,7)
            for k in range(26):
                p=Vector(rings[1+k%3][6+k%6]).lerp(Vector(rings[2+k%3][6+k%6]),rng.uniform(.1,.87))
                p.y-=.009
                w=r*rng.uniform(.013,.061)
                e.oval(p,(w,w*.72,w*.53),edge if k%4==0 else 'char' if good=='coke' else 'umber',1+j)
        for k in range(n):
            a=rng.uniform(-2.66,-.643)
            w=r*rng.uniform(.096,.213) if n<22 else r*rng.uniform(.024,.085)
            h=rng.uniform(.458,1.242)
            q=1-(h-.46)*.397
            p=(x+r*(q*cos(a)+h*.085),y+.806*r*q*sin(a),z+r*h)
            if good=='coke' and not e.small:
                axis=Vector((cos(a),sin(a),.5)).normalized()
                u=Vector((-sin(a),cos(a),0))
                v=axis.cross(u)
                e.loft('cavity',[[Vector(p)+w*(u*cos(phi)*scale+v*sin(phi)*scale*.62+axis*depth)
                    for i in range(9) for phi in [tau*i/9]]
                    for scale,depth in [(1,0),(.89,.13),(.67,.065)]],'pore',1+j)
            else:
                e.oval(p,(w,w*1.17,w*.57),'char' if n<22 else 'umber',j+1,-.52)
    return e.done('Porous '+good.replace('_',' '),[1,2,3])


def build_bog_iron_oxide(): return porous_ore('bog_iron_oxide','oxide',35)


def build_waste_metal():
    e=MarketGoods('waste_metal',28,24)
    for j in range(4):
        loops=[]
        for k in range(62):
            a=.135*k+j
            x,y,z=.338*sin(a+j)+.113*j,.331*cos(a)+.099*j,.009*k+.061*j
            loops.append([(x+d*cos(a),y+d*sin(a),z+w) for d,w in [(-.013,0),(.013,0),(.013,.099),(-.013,.099)]])
        e.loft('swarf',loops,['slate','rolled','umber','ice'][j],1+j)
    return e.done('Curled metal shavings and oxidised swarf')


def build_salvaged_plastic():
    e=MarketGoods('salvaged_plastic',48)
    supply_paint(e,'olive','333922','77782a','a1a54b')
    supply_paint(e,'tomato','8e2817','c9471f','eb592b')
    supply_paint(e,'pet','165469','4596a2','92c9ca')
    supply_paint(e,'pet_lit','458d95','9dd6d6','d6eeea')
    supply_paint(e,'pet_dark','164053','215965','4a8d93')
    supply_paint(e,'flare','fff5d7')

    # Snapped corrugated lid, an ivory sliver and the open handle of a detergent jug.
    def shard(points,z,tone,label):
        fleet_panel(e,'torn edge',[(x,y,z) for x,y in points],(0,0,-.045),tone,label)
    shard([(-.467,-.862),(.051,-1.04),(.13,-.963),(.269,-.985),(.482,-.827),
           (.71,-.912),(.72,-.757),(.779,-.731),(.733,-.686),(.797,-.557),(.756,-.466),(.89,-.328),(.832,-.292),(.815,-.178),
           (.987,.066),(.83,.168),(.81,.258),(.531,.326),(-.409,.192)],.066,'tomato',1)
    for i in range(3):
        e.rod((-.156,-.42+.305*i,.069),(.701,-.67+.305*i,.069),.024,'tomato',1)
    shard([(-.45,-.91),(-.24,-1.031),(.233,-.694),(.439,-.678),(.473,-.552),
           (.397,-.53),(.342,-.402),(-.195,-.281)],.139,'paper',2)
    for j in range(3):
        y=-.65+.305*j
        e.pipe('lid glint',[(.45,y+.101,.097),(.57,y+.061,.097),(.68,y+.032,.097)],.008,'paper',1)
    e.pipe('bright edge',[(-.367,-.915,.146),(-.179,-.741,.146),(.062,-.601,.146),(.38,-.573,.146)],.012,'flare',2)
    shard([(-.83,-.41),(-.73,.155),(-.313,.578),(-.141,.872),(-.053,.898),
           (.022,.977),(.016,.853),(.127,.808),(.252,.53),(.179,.141),(-.027,.009),(-.546,-.391)],.193,'olive',3)
    e.pipe('jug handle',[(-.783,-.175,.163),(-.799,.114,.256),(-.783,.293,.318),
                         (-.633,.554,.358),(-.428,.716,.353),(-.25,.779,.319),(-.12,.768,.192)],.124,'olive',3)
    e.pipe('handle glint',[(-.877,.213,.356),(-.74,.446,.443),(-.536,.649,.459)],.014,'paper',3)

    # A crumpled PET bottle. Pinch alternate cross sections, and connect the
    # sharp creases with contrasting triangular planes. The base has five feet.
    before=set(e.k.col.objects)
    rings=[]
    n=15
    for i,(h,r,cx,cy) in enumerate([(0,.187,0,0),(.071,.25,0,0),(.22,.26,0,0),
              (.414,.214,-.048,.006),(.605,.316,-.019,-.027),(.784,.193,.047,-.045),
              (.972,.278,.019,.004),(1.152,.244,-.013,.02),(1.32,.275,.015,0),
              (1.443,.234,.011,0),(1.592,.123,0,0),(1.623,.115,0,0)]):
        ring=[]
        for j in range(n):
            a=tau*j/n
            dent=.18*cos(a*5) if i<2 else .27*sin(3*a+i*2.86) if i<9 else 0
            w=1.20*r*(1+dent*.66)
            twist=.16*sin(i*2) if 1<i<9 else 0
            ring.append((cx+w*cos(a+twist),cy+.86*w*sin(a+twist),h+(.055*sin(a*2-i) if 2<i<9 else 0)))
        rings.append(ring)
    ob=e.loft('creased bottle',rings,'pet',4)
    for key in ('pet_lit','pet_dark','flare'): ob.data.materials.append(e.mat(key))
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)==4])
    bm.normal_update()
    for f in bm.faces:
        shade=f.normal.dot(Vector((-.58,.71,.35)))
        if shade>.91: f.material_index=3
        elif shade>.54: f.material_index=1
        elif shade<-.28: f.material_index=2
    bm.to_mesh(ob.data)
    bm.free()
    for i in range(5):
        a=tau*i/5
        e.oval((.168*cos(a),.143*sin(a),.033),(.116,.099,.078),'pet',4)
    for points in [[(-.122,.235,.17),(-.162,.204,.215),(-.097,.202,.379)],
                   [(-.074,.246,.54),(.021,.261,.589),(.094,.218,.728)],
                   [(-.073,.221,1.258),(.074,.232,1.39),(-.055,.227,1.423)]]:
        fleet_panel(e,'crease reflection',points,(0,-.015,.002),'flare',4)
    e.pin('recess',(0,0,1.652),.106,.09,'pet_dark',5)
    e.ring('open neck',(0,0,1.696),(0,0,1),.087,.115,.214,'pet_dark',5)
    for z,r in [(1.616,.145),(1.68,.129),(1.742,.128),(1.805,.126)]:
        e.ring('thread',(0,0,z),(0,0,1),.091,r,.023,'pet_lit',5)
    e.pin('open mouth',(0,0,1.797),.084,.014,'char',5)
    # Tip the threaded mouth toward the viewer where the crushed shoulder bends.
    for piece in set(e.k.col.objects)-before:
        if piece.get('part_label')==5:
            piece.data.transform(Matrix.Translation((0,0,1.61)) @ Matrix.Rotation(-.97,4,'Y')
                                 @ Matrix.Diagonal((1.21,1.21,1,1)) @ Matrix.Translation((0,0,-1.61)))
    e.layout(before,(-.515,-.872,.415),1.527,'Y')
    e.turn(set(e.k.col.objects)-before,(-.515,-.872,.415),47)
    return goods_finish(e,'Crushed blue bottle, olive handle and torn plastic lids',[1,3,4])


def build_spoil():
    e=MarketGoods('spoil',32)
    supply_paint(e,'overburden','49352c','785946','9d7b5b')
    rng=Random(410)
    e.loft('bank',[[(r*cos(a)*rng.uniform(.88,1.12),r*.591*sin(a),h*rng.uniform(.87,1.07))
                     for j in range(32) for a in [j*tau/32]]
                    for r,h in [(.933,0),(.879,.06),(.627,.179),(.414,.277),(.196,.371),(.047,.411)]],'overburden',1)
    for j in range(16):
        a=j*2.4
        r=.86 if j<8 else .619 if j<13 else .31
        e.loft('shale',[[(r*cos(a)+w*cos(b),r*.59*sin(a)+w*.608*sin(b),z+.379*(1-r)) for i in range(5) for b in [i*tau/5+a]]
                        for w,z in [(.114,0),(.142,.037),(.064,.098)]],'slate' if j%3 else 'overburden',2+j%4)
    for j in range(79):
        a=j*2.4
        r=.917*(j/79)**.5
        w=rng.uniform(.009,.034)
        e.oval((r*cos(a),r*.58*sin(a),.418*(1-r)),(w,w*.8,w*.6),'khaki' if j%2 else 'umber',1)
    if not e.small:
        for mesh in e.k.col.objects:
            for v in mesh.data.vertices:
                v.co.z *= 1.85*(1+.076*sin(v.co.x*12))
                v.co.x += .172*v.co.z
    return e.done('Low mound of disturbed soil and shale',[1,2,3])


def build_clay():
    e=MarketGoods('clay',27,21)
    supply_paint(e,'loam','784133','b96a4b','e8996a')
    for j in range(4):
        prior=set(e.k.col.objects)
        e.loft('cake',[[((.431+.022*sin(k*7+j))*signed_power(cos(k*pi/10),.55)*w,
                         .249*signed_power(sin(k*pi/10),.65)*w,z+.018*sin(k*4+j))
                        for k in range(20)] for w,z in [(.85,.01),(1,.053),(.965,.151),(.814,.227)]],'loam',1+j)
        for i in range(3):
            e.pipe('split',[(-.274+i*.184+.016*sin(k*3),-.239+.024*k,.14+.019*k) for k in range(6)],.008,'umber',1+j)
        e.layout(prior,(.041*j,.26*(1-j%2*2),.188*(j//2)),.21*sin(j*5))
    return e.done('Soft red clay with scrape marks',[1,2,3,4])


def build_dirt():
    e=MarketGoods('dirt',16)
    for i,(x,y,w,h) in enumerate([(0,.135,.624,.616),(-.363,-.219,.429,.299),(.398,-.246,.317,.231)]):
        e.spin((x,y),[(w*r,h*z) for r,z in [(0,0),(1,.002),(.762,.211),(.42,.676),(.26,.88),(.127,.969),(0,1)]],'umber' if i==0 else 'husk',i+1)
        for j in range(54):
            a=j*2.4
            r=.88*(j/54)**.5
            u=.011+.007*cos(3*j)
            e.oval((x+w*r*cos(a),y+w*r*sin(a),h*(1-r)+.009),(u,u*.83,u*.68),'husk' if i==0 else 'pearl',i+1)
    for i in range(27):
        x=.63*cos(i*2.4)
        e.oval((x,-.47+.162*sin(i*2.4),.032),(.039,.042,.026),'husk' if i%2 else 'umber',4)
    return e.done('Fine earth and scattered clods',[1,2,3])


def build_wood_ash():
    e=MarketGoods('wood_ash',23,0)
    supply_paint(e,'ash','707887','b4aea4','d4caba')
    supply_paint(e,'flake','8e8d87','d7cdba','fff0d8')
    supply_paint(e,'dust','484b55','706f72','94938b')
    supply_paint(e,'shadow','4a596a','747f8b','909299')
    supply_paint(e,'light','dfcfac','f9e4c6','ffedcf')
    rng=Random(437)
    def surface(r,a):
        wave=1+.034*sin(5*a)+.034*sin(9*a+.6)+.028*cos(14*a)+.019*cos(27*a+.7)
        x=.124*(1-r)+r*wave*cos(a)
        y=.125*(1-r)+.684*r*wave*sin(a)
        h=y-.26*sin(3.4*x+.1)
        folds=.115*sin(14*h+2*x)+.048*sin(28*h+3*cos(9*x))+.021*sin(41*y-19*x)
        z=.476*(1-r**1.47)*(1+folds+.09*sin(11*x+5*y)+.025*cos(32*x)*cos(36*y))
        return Vector((x,y,z))
    rings=[]
    for i in range(31):
        r=1-i*.033
        rings.append([surface(r,j*tau/112) for j in range(112)])
    heap=e.loft('wood ash',rings,'ash',1)
    for key in ('light','shadow','flake'): heap.data.materials.append(e.mat(key))
    for face in heap.data.polygons:
        face.use_smooth=True
        v=face.normal
        key=-v.x*.81+v.z*.52+v.y*.42
        if key>.852: face.material_index=1
        elif key>.698: face.material_index=3
        elif key<-.14: face.material_index=2
    for j in range(182):
        a=rng.uniform(0,tau)
        p=surface(rng.uniform(.13,.965),a)
        bright=j%9==1
        w=rng.uniform(.025,.055) if bright else rng.uniform(.006,.017)
        n=6
        rim=[(w*cos(t)*rng.uniform(.7,1.3),w*.67*sin(t)) for t in [tau*k/n for k in range(n)]]
        e.loft('flake' if bright else 'cinder',[[p+Vector((u*f,v*f,h-.4*(u*cos(a)+v*sin(a))))
                 for u,v in rim] for f,h in ((1,-w*.24),(.78,w*.23),(.31,.32*w))],
                 'flake' if bright else 'dust',2 if bright else 1)
    for x,y,z,angle in [(-.44,.057,.298,-.544),(.469,-.31,.165,1.01)]:
        before=set(e.k.col.objects)
        section=[(.058*cos(tau*j/11),.053*sin(tau*j/11),rng.uniform(-.057,.045)) for j in range(11)]
        e.loft('carbonised wood',[[(u*f,v*f,h+variation*dz) for u,v,dz in section]
                             for h,f,variation in ((-.157,.81,0),(.092,1,0),(.241,.88,1))],'char',3)
        for j in range(6,11):
            u,v,dz=section[j]
            e.rod((u,v,-.012),(.88*u,.88*v,.234+dz),.004,'slate',3,7)
        e.layout(before,(x,y,z),angle,'Y')
    return goods_finish(e,'Pale wood ash with powdery ridges and partly buried charred splinters',[1])
