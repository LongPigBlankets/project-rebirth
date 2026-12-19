"""Biowaste and Perished Food, after their approved second-edition posters."""
from math import sin, cos, pi, tau
import random
from mathutils import Matrix, Vector


def build_biowaste():
    e = biomass('biowaste',0,23)
    small = globals().get('RB_CARGO')
    supply_paint(e,'olive_paint','473e22','727038','979548')
    supply_paint(e,'enamel_lip','936c3b','e4c999','ffebbc')
    supply_paint(e,'green','344017','749029','a9ba47')
    supply_paint(e,'compost','4c2918','794127','a45c35')
    n = 28 if small else 128

    def spun(name,profile,tone,label):
        return e.part(pw_lathe_z(e.k,name,profile,e.mat(tone),(0,0),n),label)

    shell=spun('pail',[(0,.026),(.354,.026),(.366,.046),(.492,.887),
                       (.472,.888),(.344,.055),(0,.055)],'olive_paint',1)
    e.hosts.append(shell.name)
    spun('foot',[(0,0),(.358,0),(.368,.009),(.372,.055),(.354,.062),(0,.062)],'olive_paint',3)
    for z,r,w in [(.068,.369,.01),(.884,.486,.022)]:
        path=[(r*cos(tau*j/n),r*sin(tau*j/n),z) for j in range(n+1)]
        e.pipe('rolled_lip',path,w,'enamel_lip',2)
    # The pail has two pressed lugs and a curved bail resting against its front.
    for side in [-1,1]:
        e.block('lug',(side*.461,-.067,.71),(.086,.115,.147),'olive_paint',4,.026)
        e.pin('pivot',(side*.484,-.136,.71),.044,.044,'enamel_lip',4,'Y',n=20)
        e.pin('stud',(side*.484,-.161,.71),.022,.017,'bast',4,'Y')
    path=[]
    for j in range(51):
        a=pi*j/50
        path.append((.484*cos(a),-.157-.307*sin(a),.71-.341*sin(a)))
    e.pipe('swing_handle',path,.019,'enamel_lip',5)
    e.pipe('bail_grip',path[19:32],.029,'bast',5)

    # Gloss on the curved enamel, following the taper.
    def gloss(z,a,d):
        r=.366+(z-.046)*.126/.841+d
        return (r*sin(a),-r*cos(a),z)
    e.loft('glint',[[gloss(.097+i*.048,a,d) for a,d in
                    [(-.94,-.003),(-.94,.002),(-.78,.002),(-.78,-.003)]] for i in range(17)],'enamel_lip',1)
    e.pin('fill',(0,0,.797),.453,.073,'compost',6,n=n)
    rng=random.Random(140)
    for i in range(15 if small else 28):
        a=tau*i/10
        r=.302 if i<10 else .166 if i<20 else .058
        centre=Vector((r*cos(a),r*sin(a),.819+rng.uniform(-.018,.018)))
        w=.15 if i<10 else .137
        seg=9 if small else 16
        loops=[]
        for k,z in enumerate([-.045,0,.054,.092,.096]):
            width=w*[.63,1,.893,.54,.16][k]
            loops.append([centre+Vector((width*cos(tau*j/seg),.88*width*sin(tau*j/seg),
                                         z+.018*cos(3*tau*j/seg+i))) for j in range(seg)])
        e.soft_loft('clump',loops,'compost' if i%3 else 'bast',6,1)
    for i,(a,b,width,bend) in enumerate([
            ((-.098,-.131,.887),(-.355,-.093,1.036),.084,.036),
            ((.063,.124,.881),(.331,.155,1.048),.087,.058),
            ((-.035,-.304,.865),(.175,-.28,.988),.069,.028)]):
        leaf_blade(e,a,b,width,bend,'green',7+i,.08)
    for ob in e.k.col.objects:
        ob.data.transform(Matrix.Diagonal((1,1,.832,1)))
    return finish_biomass(e,'Olive enamel pail with rolled rim, swing handle, organic matter and leaves',[1,6])


def build_perished_food():
    e = biomass('perished_food',0,20)
    supply_paint(e,'rotting_red','842d23','be3a29','ed6951')
    supply_paint(e,'bruise','543322','7e5428','8a792e')
    supply_paint(e,'spores','536346','839774','adbc8a')
    supply_paint(e,'bloom','c3b698','efe3d0','fffae7')
    supply_paint(e,'crumb','b77e4e','dfbb94','ffe1b8')
    supply_paint(e,'peel','43201a','6c3a27','96532e')

    # A wilted tomato. Let the discoloured patch follow the lobes of its skin.
    x,y=-.428,-.119
    profile=[(.018,.065),(.016,.245),(.124,.406),(.343,.492),(.51,.495),
             (.719,.444),(.861,.30),(.889,.173),(.795,.055)]
    def skin(z,w,a):
        r=w*(1+.055*cos(a*5+z)+.031*sin(3*a+z*4))
        return (x+r*cos(a),y+r*sin(a),z)
    # Move each ring's seam so the bruise curves continuously around the fruit.
    loops=[]
    for z,w in profile:
        seam=-1.256+.146*sin(12*z)+.076*cos(22*z)
        loops.append([skin(z,w,seam+j*tau/64) for j in range(64)])
    body=e.loft('tomato',loops,'rotting_red',1)
    e.hosts.append(body.name)
    body.data.materials.append(e.mat('bruise'))
    for f in body.data.polygons:
        if f.index>=2 and (f.index-2)%64<25:
            f.material_index=1
    sub=body.modifiers.new('Soft fruit','SUBSURF')
    sub.levels=2
    bpy.context.view_layer.objects.active=body
    bpy.ops.object.modifier_apply(modifier=sub.name)
    for f in body.data.polygons:
        f.use_smooth=True
    stick(e,'wilted_stem',[(x,y,.78),(x-.04,y,.93),(x-.02,y,1.041),(x+.063,y,1.067),
                             (x+.14,y,1.006)],[.054,.046,.038,.022,.008],'olive',2)
    for j in range(5):
        a=tau*j/5+.11
        path=[(x+r*cos(a)-.032*sin(t*6),y+r*sin(a),z) for t,r,z in
              [(0,0,.863),(.28,.093,.924),(.6,.185,.928),(.84,.313,.868),(1,.396,.785)]]
        stick(e,'calyx',path,[.038,.045,.031,.018,.004],'olive',2,sides=9)

    # A slice of sour bread with a dark baked edge and irregular colonies of mould.
    outline=[(-.43,-.55),(.43,-.55),(.459,-.536),(.46,.23),(.526,.335),
             (.545,.51),(.477,.649),(.29,.746),(.123,.746),(0,.697),
             (-.15,.754),(-.346,.725),(-.526,.59),(-.546,.42),(-.46,.247),(-.459,-.536)]
    def bread_point(a,b,d):
        return (.322+.966*a+.231*b,.09+.143*b+d,.761+1.08*b-.231*a)
    crust=e.soft_loft('stale_crust',[[bread_point(a*r,b*r,d) for a,b in outline]
                         for d,r in [(-.15,.94),(-.14,1),(-.1,1.018),(.11,1.018),(.154,.93)]],
                         'ring',3,2)
    e.hosts.append(crust.name)
    e.soft_loft('crumb',[[bread_point(a*r,b*r,d) for a,b in outline]
                for d,r in [(-.174,.852),(-.171,.894),(-.144,.924),(-.129,.911)]],'crumb',3,2)

    def mould(cx,cy,w,h,phase):
        for paint,size,lift in [('bloom',1.,.187),('spores',.76,.196)]:
            def edge(a,r,d):
                wave=r*size*(1+.102*sin(6*a+phase)+.05*cos(11*a+2*phase))
                return bread_point(cx+w*wave*cos(a),cy+h*wave*(sin(a)+.31*cos(a)),d)
            e.soft_loft('mould',[[edge(j*tau/60,r,d) for j in range(60)]
                     for r,d in [(.94,-lift+.016),(1.,-lift+.003),(.93,-lift),(.19,-lift)]],paint,3,1)
    mould(-.128,.297,.206,.229,.45)
    mould(.182,-.104,.159,.193,1.35)
    for a,b in [(-.36,.28),(.136,.26),(.169,.315),(.301,-.299),(.008,-.263),(.258,.128),(-.263,.531)]:
        mould(a,b,.019,.021,a*15)

    # A soft, blackening banana curved up at the stalk, with a stripe of surviving yellow.
    loops=[]
    for i in range(43):
        t=i/42
        r=.045+.144*sin(t*pi)**.57
        centre=Vector((-.759+1.477*t,-.628-.063*sin(t*pi),.239+.345*t*t-.129*sin(t*pi)))
        u=Vector((-.488*t+.239*cos(t*pi),0,1)).normalized()
        loops.append([centre+u*r*cos(tau*j/20)+Vector((0,-r*.826*sin(tau*j/20),0))
                      for j in range(20)])
    banana=e.loft('blackened_peel',loops,'peel',4)
    e.hosts.append(banana.name)
    for tone in ['straw','fissure','cork']:
        banana.data.materials.append(e.mat(tone))
    for f in banana.data.polygons:
        if f.index<2: continue
        k,j=divmod(f.index-2,20)
        if j in [0,1,19] and 2<k<37 and not (j==1 and 25<k<31):
            f.material_index=1
        elif j in [6,7,8,9] or (k-9)**2+(j-3)**2<4:
            f.material_index=2
        elif j in [2,3]: f.material_index=3
    stick(e,'tip',[(.688,-.633,.555),(.747,-.625,.601),(.764,-.613,.667)],
          [.059,.054,.046],'fissure',4,cut='bast')
    return finish_biomass(e,'Bruised tomato, mouldy bread and overripe banana',[1,3,4])
