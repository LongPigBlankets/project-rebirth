"""Garden harvests. Follow the three existing produce posters with the standard rig."""
from math import cos, sin, pi, tau


def produce_body(e, name, centre, profile, tone, label, *, lobes=0, phase=0, depth=1.):
    """Cross sections (height, radius, lateral offset) from stem to tip or base to crown."""
    loops = []
    for z,w,dx in profile:
        row = []
        for i in range(48):
            a = tau*i/48
            r = w*(1+lobes*cos(a*5+phase)+.012*sin(a*3+z*3))
            row.append((centre[0]+dx+r*cos(a),centre[1]+r*depth*sin(a),centre[2]+z))
        loops.append(row)
    ob = e.soft_loft(name,loops,tone,label,1)
    e.hosts.append(ob.name)


def produce_leaf(e, name, path, side, width, tone, label, ripple=0):
    # A broad cupped blade, folded on the midrib and curled at the tip.
    loops = []
    for j in range(25):
        t = (1-cos(j*pi/24))*.5
        base = Vector(path(t))
        w = width*(.021+sin(pi*t)**.48)*(.61+.63*t)
        row = []
        for thick,ids in [(-.008,range(-6,7)),(.008,range(6,-7,-1))]:
            for i in ids:
                v = i/6
                edge = 1+ripple*sin(18*t+v*2)*v*v
                p = base+Vector(side)*w*v*edge
                p.y += thick+w*(.34*v*v+.24*abs(v)+ripple*sin(11*t+5*v)*v*v)
                p.z += ripple*w*sin(7*v+t*12)*v*v + .03*w*v*v
                row.append(p)
        loops.append(row)
    e.soft_loft(name,loops,tone,label,1)


def tomato(e, x, y, r, label):
    produce_body(e,'tomato',(x,y,r*.84),[(z*r,w*r,0) for z,w in
        [(-.81,.11),(-.84,.31),(-.70,.68),(-.39,.925),(.03,1),(.45,.94),
         (.71,.74),(.85,.44),(.78,.22),(.65,.075)]],'enamel_red',label,lobes=.036,phase=x)
    for i in range(5):
        a = i*tau/5+.27
        loops = []
        for t,w,h in [(0,.09,.69),(.23,.136,.84),(.46,.10,.875),(.65,.045,.82),(.8,.004,.699)]:
            loops.append([(x+r*(t*cos(a)-v*sin(a)),y+r*(t*sin(a)+v*cos(a)),r*(h+.84+z))
                          for v,z in [(-w,0),(0,.07),(w,0),(0,-.055)]])
        e.soft_loft('calyx',loops,'enamel_forest',label+1,1)
    e.pipe('stem',[(x+.084*r*sin(t*2.2),y+t*.035,r*(1.57+.43*t)) for t in
                   (0,.2,.4,.6,.8,1)],r*.054,'enamel_forest',label+1)


def build_vegetables(good='vegetables'):
    e = Preserve(good,0,26)
    # Fan of overlapping lettuce leaves behind the tomatoes.
    for i,(dx,dy,h,w) in enumerate([(-.69,.11,.87,.32),(-.34,.18,1.19,.37),
            (.07,.20,1.32,.38),(.54,.09,1.06,.36),(-.58,-.22,.66,.31),
            (.03,-.26,.94,.43),(.52,-.26,.82,.292)]):
        def rib(t):
            return (-.26+dx*t+.125*sin(pi*t*1.7+i)*t,.26+dy*t+.16*t*t,
                    .083+h*t+.043*sin(pi*t*3+i)*t)
        produce_leaf(e,'lettuce',rib,(1,.12,-dx),w,'enamel_green' if i in (1,4,6) else 'enamel_lime',1+i%2,.14)
        loops = []
        for j in range(16):
            x,y,z = rib(.18+.047*j)
            r = .004+.026*(1-j/15)
            loops.append([(x+r*cos(a),y-.01+.013*sin(a),z) for a in [k*pi/6 for k in range(12)]])
        e.soft_loft('rib',loops,'enamel_forest' if i in (1,4,6) else 'enamel_green',1+i%2,1)
    tomato(e,.266,.031,.353,3)
    tomato(e,-.386,-.444,.412,5)
    # Expose the seeded end of the cucumber to the viewer.
    before = set(e.k.col.objects)
    produce_body(e,'cucumber',(0,0,0),[(0,.202,0),(.009,.226,0),(.087,.23,0),
        (.419,.214,.018),(.881,.206,.041),(1.095,.189,.018),(1.165,.131,.006),
        (1.194,.054,0)],'enamel_forest',7,lobes=.019)
    e.lathe('cut',0,0,[(-.009,.182),(-.008,.205),(.02,.205)],'enamel_lime',8)
    for i in range(3):
        a = tau*i/3
        e.oval('seed',(.081*cos(a),.081*sin(a),-.010),(.024,.042,.005),'enamel_olive',8)
    for a in (2.99,3.58,4.29):
        e.pipe('stripe',[(.021+.218*cos(a),.222*sin(a),.08),(.034+.214*cos(a),.207*sin(a),.55),
                         (.04+.198*cos(a),.192*sin(a),1.)],.012,'enamel_green',7)
    for ob in set(e.k.col.objects)-before:
        ob.data.transform(Matrix.Translation((-.089,-.928,.365)) @ Matrix.Rotation(.79,4,'Z')
                          @ Matrix.Rotation(pi/2+.153,4,'Y'))
    return e.finish('Ruffled lettuce, two vine tomatoes and a cut cucumber')


def build_fruit(good='fruit'):
    e = Preserve(good,0,20)
    produce_body(e,'pear',(.251,.27,0),[(.03,.085,0),(.013,.245,0),(.074,.354,0),
        (.26,.489,0),(.419,.492,0),(.633,.401,.015),(.837,.24,.016),
        (1.08,.209,.017),(1.147,.129,.03),(1.16,.063,.046),(1.12,.021,.052)],
        'grain_husk',1,lobes=.018)
    e.pipe('pear_stalk',[(.287+.085*t*t,.27,1.109+.246*t) for t in (0,.3,.6,.8,1)],
           .031,'enamel_brown',2)
    produce_leaf(e,'pear_leaf',lambda t:(.31+.55*t,.259-.09*t,1.232+.088*t+.079*sin(pi*t)),
                 (-.15,0,1),.121,'enamel_green',3)
    produce_body(e,'apple',(-.318,-.29,0),[(.078,.05,0),(.013,.154,0),(.025,.276,0),
        (.102,.373,0),(.303,.482,-.01),(.559,.551,-.014),(.75,.52,-.025),
        (.88,.383,-.026),(.913,.251,-.02),(.848,.114,-.008),(.761,.026,0)],
        'thread_red',4,lobes=.028)
    e.pipe('apple_stalk',[(-.32-.092*t*t,-.29, .773+.315*t) for t in (0,.3,.6,.8,1)],
           .037,'enamel_brown',5)
    # A forked vine peeks through the bunch in the foreground.
    e.pipe('vine',[(.23,-.50,.23),(.38,-.42,.375),(.689,-.33,.536),(.839,-.24,.65)],
           .022,'jute',6)
    e.pipe('spur',[(.532,-.388,.45),(.48,-.32,.52),(.37,-.27,.555)],.014,'jute',6)
    for i,(x,y,z,r) in enumerate([(.327,-.32,.495,.179),(.561,-.366,.262,.181),
            (.76,-.369,.355,.163),(.206,-.631,.352,.178),(.051,-.76,.151,.151),
            (.54,-.659,.166,.167),(.303,-.843,.191,.17),(.477,-.773,.411,.181)]):
        e.oval('grape',(x,y,z),(r,r*.97,r*1.04),'enamel_violet',7+i,.21)
    return e.finish('Stemmed red apple, golden pear with a curled leaf and a bunch of purple grapes')


def build_starch_roots(good='starch_roots'):
    e = Preserve(good,0,29)
    # The smaller orange root tapers towards the overlap with the potato.
    produce_body(e,'carrot',(-.209,.06,0),[(.021,.011,0),(.097,.044,.035),
        (.41,.106,.186),(.818,.183,.392),(1.01,.216,.483),(1.096,.187,.53),
        (1.133,.09,.534),(1.11,.021,.531)],'enamel_orange',1,depth=1.15)
    for k in range(3):
        t = .62+.18*k
        x = -.209+t*.48
        r = .2*t
        e.pipe('crease',[(x+r*u,-.043-1.02*r+.06+.46*r*u*u,t-.385*r*u+.017*cos(4*u))
                         for u in (-.7,-.4,-.2,.1,.32,.56)],.009,'enamel_brown',1)
    for j in range(4):
        def tip(t):
            return (.309+t*(j*.175-.116),.025+.017*j,1.075+(.43-.087*j)*t+.049*sin(t*pi))
        produce_leaf(e,'sprig',tip,(1,0,-j*.35),.061,'enamel_green' if j%2 else 'enamel_olive',2,.12)
    before = set(e.k.col.objects)
    produce_body(e,'potato',(0,0,0),[(-.452,.07,.01),(-.399,.239,0),(-.303,.316,.015),
        (-.138,.371,.03),(.053,.357,.017),(.236,.329,0),(.392,.248,-.014),(.474,.074,0)],
        'jute_light',3,lobes=.027,depth=.931)
    for x,y,z in [(-.198,-.304,-.045),(-.245,-.204,.198),(-.253,-.117,-.234)]:
        e.oval('eye',(x,y,z),(.025,.032,.043),'enamel_brown',3,.673)
    for ob in set(e.k.col.objects)-before:
        ob.data.transform(Matrix.Translation((-.514,-.168,.392)) @ Matrix.Rotation(.71,4,'Z')
                          @ Matrix.Rotation(1.386,4,'Y'))
    before = set(e.k.col.objects)
    produce_body(e,'sweet_potato',(0,0,0),[(0,.251,0),(.014,.269,0),(.106,.283,.007),
        (.485,.307,.018),(.739,.264,.025),(.891,.198,.024),(1.084,.085,-.03),
        (1.179,.044,-.118),(1.208,.013,-.179)],'enamel_wine',4,lobes=.021,depth=.91)
    e.lathe('orange_flesh',0,0,[(-.023,.11),(-.023,.217),(-.022,.235),(-.007,.236),(.014,.233)],'enamel_orange',5)
    for ob in set(e.k.col.objects)-before:
        ob.data.transform(Matrix.Translation((-.258,-.807,.469)) @ Matrix.Rotation(.785,4,'Z')
                          @ Matrix.Rotation(1.757,4,'Y'))
    return e.finish('Dimpled potato with a leafy carrot and a cut orange-fleshed sweet potato')
