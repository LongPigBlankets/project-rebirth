"""Cannery goods, refinery residue and service emblems for the Rebirth HUD."""
from math import cos, sin, pi, tau, sqrt
from mathutils import Matrix, Vector


def build_tinned_goods():
    e = MarketGoods('tinned_goods', 20)
    supply_paint(e, 'sea', '05263a', '04687a', '0c93a1')
    supply_paint(e, 'garden', '1f4115', '4d831c', '8bb929')
    supply_paint(e, 'tomato', '8b1114', 'cd2013', 'f74518')
    supply_paint(e, 'cream', 'ffd18b', 'ffebb6', 'fff8dc')
    supply_paint(e, 'tinplate', '526379', 'a7b7c0', 'dae1dd')
    n = 20 if e.small else 64
    h = .879
    for j, (x, z, paint) in enumerate([(-.5,0,'sea'), (.5,0,'garden'), (0,h,'tomato')]):
        before = set(e.k.col.objects)
        label = j*2+1
        e.pin('label', (0,0,h/2), .482, h-.05, paint, label, n=n)
        for side in (0,h):
            d = 1 if side == 0 else -1
            e.pin('rolled seam', (0,0,side+.032*d), .5, .064, 'tinplate', label+1, n=n)
            e.pin('paper trim', (0,0,side+.133*d), .485, .033, 'cream', label, n=n)
        if e.small:
            e.pin('tab', (.036,0,h+.009), .12, .022, 'rolled', label+1, n=12)
            e.pin('tab hole', (.021,-.029,h+.02), .06, .009, 'slate', label+1, n=10)
        else:
            for r in (.448, .35, .303):
                e.ring('pressed lid', (0,0,h+.002), (0,0,1), r-.02, r, .012, 'rolled', label+1)
            e.pin('shadow in tab', (.02,-.08,h+.005), .106, .014, 'slate', label+1, n=32)
            e.ring('ring pull', (.02,-.08,h+.022), (0,0,1), .09, .134, .032, 'ice', label+1)
            e.loft('pull tab', [[(-.104,.002,t),(.15,.002,t),(.205,.193,t),(.067,.22,t)]
                               for t in (h+.01,h+.038)], 'ice', label+1)
            e.pin('rivet', (.126,.15,h+.025), .042, .05, 'slate', label+1)
        # Strips of ink follow the cylinder, even at the outer tips of the fins.
        def mark(profile, tone='cream', depth=.489):
            loops = []
            for (a,b,c),(u,v,w) in zip(profile,profile[1:]):
                steps = max(1,round((u-a)* (10 if e.small else 38)))
                for step in range(steps):
                    t = step/steps
                    loops.append((a+(u-a)*t,b+(v-b)*t,c+(w-c)*t))
            loops.append(profile[-1])
            e.loft('food emblem', [[(s, -sqrt(r*r-s*s), h/2+t) for r,t in
                                    [(depth-.012,l),(depth,l),(depth,q),(depth-.012,q)]]
                                   for s,l,q in loops],tone,label)
        def disc(cx,cz,rx,rz,tone='cream',r=.489):
            count = 8 if e.small else 20
            mark([(cx+rx*cos(a),cz-rz*sin(a),cz+rz*sin(a))
                  for a in [pi-.035-i*(pi-.07)/count for i in range(count+1)]],tone,r)
        if j == 0:
            mark([(-.37,-.14,.17),(-.317,-.01,.06),(-.23,-.035,.034),
                  (-.12,-.102,.121),(.038,-.121,.144),(.184,-.091,.135),
                  (.287,-.046,.103),(.363,.04,.061)])
            mark([(-.15,.177,.18),(-.099,.103,.202),(-.045,.125,.203),(.06,.137,.15)])
            mark([(.025,-.185,-.18),(.081,-.172,-.10),(.178,-.093,-.086)])
            disc(.238,.067,.022,.022,'char',.495)
        elif j == 1:
            mark([(-.34,-.19,-.18),(-.205,-.23,-.174),(-.06,-.218,-.172),
                  (.124,-.122,-.052),(.239,.011,.08),(.36,.23,.24)])
            mark([(-.34,-.19,-.18),(-.166,.004,.04),(-.04,.084,.108),(.282,.214,.228),(.358,.236,.242)])
            for i in (-1,0,1):
                disc(i*.14, .075*i, .061, .061)
        else:
            disc(0,-.038,.246,.176)
            mark([(-.173,.155,.16),(-.084,.152,.21),(-.023,.117,.181),(.035,.124,.246),
                  (.047,.132,.25),(.085,.163,.196),(.164,.163,.17)],'cream',.493)
            mark([(-.113,.074,.078),(-.046,.147,.16),(.024,.085,.174),(.056,.132,.15),(.128,.073,.08)],'tomato',.497)
        e.layout(before, (x,0,z), 0)
    return e.done('Three ring-pull tins with tomato, fish and pea labels',range(1,7))


def build_red_mud():
    e = MarketGoods('red_mud', 28)
    supply_paint(e, 'blue_drum', '0b2237', '15536a', '307993')
    supply_paint(e, 'rust_red', '791909', 'b82e0d', 'da390c')
    supply_paint(e, 'oxide', 'b2280e', 'e94a0c', 'ff6817')
    supply_paint(e, 'reflection', 'fff2b5')
    # In transit the drum is closed. The icon cuts away the lid to show the slurry.
    h = 2.64 if e.small else 1.22
    n = 32 if e.small else 96
    if e.small:
        # Separate wall sections keep the stripe intact when Godot simplifies distant loads.
        for low,high,paint in [(.019,.265,'blue_drum'),(.265,.652,'rust_red'),(.652,.984,'blue_drum')]:
            e.pin('drum section', (0,0,h*(low+high)/2), .952, h*(high-low), paint, 1, n=n)
    else:
        e.pin('drum', (0,0,h/2), .952, h-.107, 'blue_drum', 1, n=n)
    for z in (.054, .265*h, .652*h):
        e.pin('rolling hoop', (0,0,z), .984, .083, 'ice', 2, n=n)
    e.ring('chime', (0,0,h-.042), (0,0,1), .898, 1, .084, 'ice', 2)
    if e.small:
        e.pin('sealed lid', (0,0,h-.047), .909, .064, 'rust_red', 3, n=n)
        e.pin('bung', (.614,0,h-.01), .135, .061, 'slate', 2)
        e.pin('bung cap', (.614,0,h+.02), .086, .016, 'ice', 2)
        return e.done('Sealed wet residue drum with red identification band', [1,2,3])
    e.pin('slurry', (0,0,h-.067), .911, .075, 'rust_red', 3, n=n)
    def ripple(cx,cy,r,start,sweep,width,paint):
        loops=[]
        for j in range(27):
            t = j/26
            a = start+sweep*t
            w = width*(.025+sin(pi*t))
            d = r*(1-.32*t)
            z = h-(.021 if paint=='reflection' else .025)
            loops.append([(cx+(d+u)*cos(a), cy+(d+u)*sin(a), z+v)
                          for u,v in ((-w,0),(w,0),(w,-.012),(-w,-.012))])
        e.loft('liquor swirl', loops, paint, 3)
    for params in [(0,0,.88,.37,2.54,.042),(.04,.08,.61,1.45,2.78,.074),
                   (.29,-.27,.47,.45,2.35,.059),(-.21,.045,.575,-2.1,2.32,.047),
                   (.05,.01,.881,-1.27,1.22,.033)]:
        ripple(*params,'oxide')
    ripple(0,0,.858,2.08,.85,.023,'reflection')
    ripple(.16,-.03,.725,-1.17,.66,.017,'reflection')
    for x,low,w in [(-.146,.524,.095),(.297,.952,.052)]:
        # Follow the chime into a taper, with a rounded bead at the end.
        loops=[]
        for z,d,b in [(low-.071,.97,.12),(low-.044,.979,.84),(low,.98,1),
                      (low+.08,.978,.74),(1.094,.974,1),(1.17,.943,1.77),
                      (1.218,.913,2.68),(1.249,.925,1.07)]:
            loops.append([(x+w*b*cos(a),-d+.48*x*x+w*min(.99*b,1.46)*sin(a),z)
                          for a in [tau*j/24 for j in range(24)]])
        e.soft_loft('viscous drip', loops, 'rust_red', 3, 2)
        e.oval((x-.019, -.979+.48*x*x-.807*w, low+.011), (.014,.011,.038), 'reflection', 3)
    return e.done('Alkaline red mud in an open, blue steel drum', [1,2,3])


def build_maintenance():
    e = MarketGoods('maintenance', 78)
    supply_paint(e, 'brass', '884411', 'e88a05', 'ffbd16')
    supply_paint(e, 'lip', '8a4109', 'ffaf0a', 'ffda61')
    supply_paint(e, 'alloy', '173756', '7195ae', 'c2d4df')
    supply_paint(e, 'shine', 'ffe9ad', 'fff2cc', 'fff9dc')
    e.ring('gear web', (0,0,.134), (0,0,1), .39, .747, .268, 'brass', 1)
    e.ring('hub', (0,0,.267), (0,0,1), .39, .533, .045, 'lip', 2)
    supply_paint(e, 'bore', '0a2540')
    e.pin('bore shadow', (0,0,.017), .415, .03, 'bore', 2, n=64)
    for j in range(10):
        a = j*tau/10 - .134
        def tooth(base, tip, z):
            return [(r*sin(a+u),r*cos(a+u),z) for u,r in
                    [(-.189,base),(-.116,tip),(.116,tip),(.189,base)]]
        e.loft('tooth', [tooth(.68,.97,0), tooth(.68,.97,.246), tooth(.68,.947,.268)], 'brass',1)
        e.loft('highlight', [[(r*sin(a+t),r*cos(a+t),z) for r,t in ((.928,-.111),(.954,-.111),(.954,.111),(.928,.111))] for z in (.253,.269)], 'lip',1)
    # Forged combination spanner, with an open jaw and a twelve-point box end.
    before = set(e.k.col.objects)
    def raised(name, points, z, depth, tone, label=3):
        e.loft(name, [[(x,y,k) for x,y in points] for k in (z,z+depth)],tone,label)
    edge = [(-.777,.194),(-.671,.139),(-.58,.125),(.429,.125),(.538,.141),(.697,.222)]
    raised('shaft',edge+[(x,-y) for x,y in reversed(edge)],.30,.122,'alloy')
    def grip(r):
        return [(x+r*cos(t),r*sin(t)) for x,a in ((.434,-pi/2),(-.578,pi/2))
                for t in [a+pi*j/16 for j in range(17)]]
    raised('channel',grip(.077),.418,.012,'rolled')
    raised('inlay',grip(.06),.428,.008,'ice')
    profile = [(1.175,.154),(.832,.154),(.749,.083),(.749,-.083),(.832,-.154),(1.175,-.154)]
    profile += [(.87+.34*cos(a),.34*sin(a)) for a in [-.51-(tau-1.02)*j/44 for j in range(45)]]
    raised('open jaw',profile,.289,.145,'alloy')
    # A dark splined recess sits between the two concentric steel lips.
    e.ring('socket',(-.92,0,.359),(0,0,1),.14,.269,.14,'alloy',3)
    e.ring('polished edge',(-.92,0,.431),(0,0,1),.219,.255,.011,'shine',3)
    e.ring('socket wall',(-.92,0,.427),(0,0,1),.138,.201,.011,'slate',3)
    points=[(-.92+(.145+.023*(j%2))*cos(j*tau/24),(.145+.023*(j%2))*sin(j*tau/24)) for j in range(24)]
    raised('spline',points,.428,.009,'char')
    for side in (-1,1):
        e.pipe('edge reflection',[(x,side*y,.427) for x,y in edge[1:-1]],.009,'shine',3)
    e.pipe('polished jaw',[(.87+.315*cos(t),.315*sin(t),.436) for t in [.62+j*.061 for j in range(30)]],.012,'shine',3)
    e.layout(before, (0,0,0), pi/4-.037)
    return e.done('Silver combination spanner over a ten-tooth brass wheel', [1,2,3])


def build_compute():
    e = MarketGoods('compute', 85)
    supply_paint(e, 'cloud', '061e57', '083caa', '0554ed')
    supply_paint(e, 'dusk', '041f56')
    supply_paint(e, 'spark', 'ffedc0')
    supply_paint(e, 'cyan', '7ad9dd')
    supply_paint(e, 'contact', 'a55309', 'f2a207', 'ffbf0c')

    def plate(name, edge, z, thick, paint, label):
        e.loft(name, [[(x,y,d) for x,y in edge] for d in (z, z+thick)], paint, label)

    def arc(x, y, radius, a, b, n=32):
        return [(x+radius*cos(t),y+radius*sin(t)) for t in [a+(b-a)*i/n for i in range(n+1)]]

    # A single continuous cloud outline keeps the lobes free of internal seams.
    side = arc(.66,.024,.34,-pi/2,1.065) + arc(.49,.254,.335,.209,1.568)
    outline = side + arc(0,.493,.5,.199,pi-.199,56) + [(-x,y) for x,y in reversed(side)]
    plate('cloud',outline,.099,.083,'cloud',1)
    for i in range(-2,3):
        x = i*.275
        y = -.903 if i==0 else -.757
        end = x if abs(i)<2 else i*.364
        half = [(x,-.263),(x,-.442),(end,-.615),(end,y)]
        edge = [(u-.044,v) for u,v in half]+[(u+.044,v) for u,v in reversed(half)]
        plate('trace',edge,.026,.081,'contact',2)
        e.pipe('trace shine',[(u-.032,v,.108) for u,v in half],.007,'spark',2)
        e.pin('contact pad',(end,y,.084),.109,.083,'contact',2,n=48)
        e.pin('pad shadow',(end+.006,y-.012,.128),.094,.012,'golden',2,n=48)
        e.pin('pad face',(end-.01,y+.012,.136),.09,.007,'contact',2,n=48)
        e.pipe('glint',[(u,v,.145) for u,v in arc(end-.009,y+.014,.079,1.69,2.91,12)],.009,'spark',2)

    def gleam(cx,cy,r,a,b,width,paint):
        edge=arc(cx,cy,r,a,b)
        for i in range(32):
            t=(i+.5)/32
            angle=b+(a-b)*t
            radius=r-width*sin(pi*t)
            edge.append((cx+radius*cos(angle),cy+radius*sin(angle)))
        plate('enamel reflection',edge,.181,.006,paint,1)

    gleam(0,.493,.476,1.24,2.94,.049,'spark')
    gleam(-.49,.254,.313,1.29,3.01,.039,'spark')
    gleam(-.66,.024,.318,1.91,3.29,.044,'spark')
    gleam(.49,.254,.312,.865,2.13,.026,'spark')
    gleam(.66,.024,.316,-1.58,.65,.092,'dusk')
    plate('deep edge', [(-.786,-.261),(-.25,-.276),(-.199,-.106)], .183,.007,'dusk',1)
    plate('deep edge', [(-.081,-.28),(.66,-.291),(.91,-.105)], .183,.007,'dusk',1)
    bolt = [(.29,.884),(-.345,.239),(-.079,.239),(-.288,-.260),(.352,.435),(.103,.435)]
    plate('bolt',bolt,.19,.054,'spark',3)
    plate('facet',[bolt[0],(-.012,.421),bolt[-1]],.243,.006,'cyan',3)
    plate('facet',[bolt[3],(.214,.418),bolt[4]],.243,.006,'cyan',3)
    return e.done('Cloud service with a lightning bolt and five gold circuit contacts',[1,2,3])
