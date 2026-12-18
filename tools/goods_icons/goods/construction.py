"""Construction goods from the existing sack and ribbed steel posters."""
from math import cos, sin, pi, tau
import random


def cement_pack(e):
    # Sealed kraft valve bag laid on its broad face. Flat centre for the print.
    rings = []
    for z,w,d in [(0,.189,.111),(.003,.201,.127),(.021,.216,.144),
                  (.048,.218,.15),(.083,.216,.144),(.103,.201,.127),(.106,.187,.11)]:
        rings.append([(w*signed_power(cos(t),.33),d*signed_power(sin(t),.33),z)
                      for t in (i*pi/16 for i in range(32))])
    bag = e.loft('kraft',rings,'jute_light',1)
    e.hosts.append(bag.name)
    for face in bag.data.polygons:
        face.use_smooth = len(face.vertices)==4
    for hand in (-1,1):
        # Pinched ends with a folded return, distinct from stitched burlap.
        e.loft('gusset',[[(hand*x,y*d,.053+z*h) for y,z in
                 [(-1,-.55),(-.85,-1),(.85,-1),(1,-.55),(1,.55),(.85,1),(-.85,1),(-1,.55)]]
                 for x,d,h in [(.19,.125,.046),(.218,.133,.038),(.23,.128,.012)]],
                 'jute_light',1)
        e.block('seal',(hand*.231,0,.052),(.008,.257,.023),'jute',1,.002)
        e.block('stripe',(hand*.145,0,.1066),(.034,.218,.001),'thread_red',2)
        e.block('keyline',(hand*.115,0,.1066),(.007,.218,.001),'thread_red',2)
    # Three grey masonry blocks stamped within the two red bands.
    for x,y,w in [(0,.032,.15),(-.04,-.03,.07),(.04,-.03,.07)]:
        e.block('masonry',(x,y,.1066),(w,.05,.001),'steel_dark',3)


def build_cement():
    e = Preserve('cement',15,16)
    if globals().get('RB_CARGO'):
        cement_pack(e)
        return e.finish('Stackable folded kraft cement bag with two red bands')
    # Flatten the paper into gussets at the base and crease it below the flap.
    def kraft(name,profile,paint,label):
        loops = []
        dense = []
        for start,end in zip(profile,profile[1:]):
            count = max(1,round((end[0]-start[0])/.024))
            dense.extend(tuple(a+(b-a)*j/count for a,b in zip(start,end)) for j in range(count))
        for z,w,d,fold,lean in dense+[profile[-1]]:
            row = []
            for i in range(96):
                t = tau*i/96
                u,v = signed_power(cos(t),.38),signed_power(sin(t),.42)
                crease = .42*cos(9*t+3*z)+.51*sin(5*t-2*z)+.38*cos(t*13+z*6)
                side = abs(u)**6
                x = -.335+w*u+fold*.43*crease*side+lean
                y = .02+d*v+fold*(crease*side+.27*sin(3*t+6*z))
                # Diagonal paper buckles near the pinched edges fade into a broad front.
                if v<0 and name=='paper_sack':
                    for h,slope,side in [(.15,.223,-1),(.31,-.335,1),(.73,-.31,1),(.837,.181,-1)]:
                        depth = max(.0,u*side+.12)
                        ridge = (z-h-slope*u)/(.027+.029*depth)
                        y += depth*(.083*math.exp(-ridge**2)-.044*math.exp(-(ridge-1.2)**2))
                row.append((x,y,z+.083*z*u+.014*z*cos(3*t)))
            loops.append(row)
        ob = e.soft_loft(name,loops,paint,label,1)
        e.hosts.append(ob.name)
    kraft('paper_sack',[(.004,.435,.21,.01,0),(.017,.497,.237,.021,0),
        (.064,.488,.246,.028,0),(.132,.452,.24,.042,0),(.247,.44,.256,.029,0),
        (.44,.456,.258,.012,-.008),(.728,.443,.237,.018,-.005),(.86,.429,.226,.036,.017),
        (.957,.45,.171,.014,.021),(1.065,.42,.109,.009,.024)],'jute_light',1)
    kraft('folded_lip',[(.913,.465,.206,.012,.022),(.924,.48,.225,.009,.023),
        (.961,.481,.218,.012,.026),(1.082,.471,.145,.014,.029),
        (1.118,.459,.109,.008,.032),(1.124,.438,.084,.006,.032)],'label_paper',2)
    rnd = random.Random(44)
    loops = []
    for h,r in [(.003,.66),(.04,.631),(.126,.53),(.24,.433),(.33,.354),
                (.456,.224),(.546,.155),(.608,.074),(.618,.041)]:
        ring = []
        for i in range(36):
            t = tau*i/36
            w = r*(1+.091*cos(t*5+h*4)+.05*sin(t*8)+rnd.uniform(-.053,.053))
            ring.append((.413+w*cos(t)-h*.148,.163+w*.729*sin(t),h+rnd.uniform(-1,1)*min(.023,h*.29)))
        loops.append(ring)
    powder = e.soft_loft('powder',loops,'glass_clear',3,1)
    e.hosts.append(powder.name)
    # Specks lie on the grains of the sloped face, with no halo around the pile.
    for poly in list(powder.data.polygons)[::6]:
        if poly.normal.z<.2 or poly.center.y>.17:
            continue
        x,y,z = poly.center
        r = rnd.uniform(.003,.009)
        e.oval('grit',(x,y,z),(r,r,r),'enamel_grey',3)
    for j in range(13):
        x = rnd.uniform(.09,.962)
        r = rnd.uniform(.009,.045)
        y = -.32+.28*(x-.31)**2+rnd.uniform(-.075,.04)
        e.oval('crumb',(x,y,r*.6),(r,r*.95,r*.6),'galvanised',3)
    return e.finish('Creased kraft valve sack with folded lip beside a spill of grey cement')


def build_rebar():
    e = Machine('rebar',42,36)
    if globals().get('RB_CARGO'):
        return rebar_bundle(e,.47)
    # The shear faces are bright, while alternating skew ribs catch light on the shafts.
    for i,x in enumerate((-.445,0,.445)):
        z = .174
        y = (-.059,-.138,-.015)[i]
        shaft = 'steel_dark' if i<2 else 'pan_steel'
        bar = e.pin('shaft',(x,y,z),.146,2.425,shaft,i+1,'Y',64)
        e.hosts.append(bar.name)
        e.pin('cut',(x,y-1.215,z),.137,.008,'enamel_light_grey',i+4,'Y',64)
        for j in range(4):
            d = -.096+.021*j
            span = (.128**2-d*d)**.5
            e.pipe('shear_mark',[(x+.707*(d+t),y-1.219,z+.707*(d-t)) for t in
                   (-span,span)],.003,'steel',i+4)
        e.pin('back',(x,y+1.215,z),.138,.008,'galvanised',i+1,'Y',64)
        for side in (-1,1):
            e.pin('longitudinal',(x+.143*side,y,z),.011,2.392,shaft,i+1,'Y',12)
        for j in range(11):
            loops = []
            for along,r in [(-.032,.14),(-.021,.163),(-.012,.17),(.008,.17),(.02,.16),(.032,.14)]:
                row = []
                for k in range(40):
                    a = tau*k/40
                    row.append((x+r*cos(a),y-1.039+j*.207+along+.12*cos(a),z+r*sin(a)))
                loops.append(row)
            e.soft_loft('rib',loops,'galvanised' if i<2 else 'steel',i+1,1)
    return e.finish('Three deformed steel bars with raised ribs, longitudinal seams and bright cut ends')


def rebar_bundle(e,length):
    # Different cuts of the same round stock. The timbers and bands belong to
    # this bundle, so the bars stay on their supports even on a partial load.
    portable = length<1
    long_stock = length>2
    half = length*.5
    foot = 0 if portable else .037
    positions = [t*length for t in ((-.413,-.205,0,.205,.413) if long_stock else (-.32,.32))]
    for layer,count in enumerate((5,4,5)):
        z = foot+.021+.034*layer
        for i in range(count):
            x = (i-(count-1)*.5)*.039
            inset = .006*((layer+3*i)%4)
            tone = ('steel_dark','pan_steel','enamel_grey','steel_dark','steel_dark')[(i+layer)%5]
            bar = e.pin('rod',(x,0,z),.0187,length-2*inset,tone,1,'Y',10)
            e.hosts.append(bar.name)
            # Fresh cut faces use a brighter tone than the mill scale.
            bar.data.materials.append(e.mat('steel'))
            for face in bar.data.polygons:
                if len(face.vertices)>4:
                    face.material_index = 1
                    face.use_smooth = False
            if layer!=2:
                continue
            ribs = 5 if portable else (32 if long_stock else 14)
            for j in range(ribs):
                # Stagger the raised ribs so adjacent rods read as separate lengths.
                y = (j+.5+(.14 if portable else .29)*sin(2.47*i))*length/ribs-half
                if min(abs(y-p) for p in positions)<.046:
                    continue
                # Shallow angled ribs only on the exposed top courses.
                width = .017 if long_stock else .008
                e.loft('deformation',[[(x+r*cos(a),y+d+.009*cos(a),z+r*sin(a))
                           for r,d in [(.017,-width),(.0217,-width*.42),
                                       (.0217,width*.42),(.017,width)]]
                           for a in [k*pi/4 for k in range(5)]],'galvanised',1)
    for y in positions:
        if not portable:
            e.block('bearer',(0,y,.0185),(.225,.104,.037),'jute',2,.003)
        w = .027 if portable else .052
        # The folded strap crosses the outer edges of both rows.
        for x in (-.099,.099):
            e.block('band',(x,y,foot+.055),(.005,w,.109),'enamel_gold',3)
        for z in (foot+.002,foot+.110):
            e.block('band',(0,y,z),(.2,w,.004),'enamel_gold',3)
        e.block('crimp',(.016,y,foot+.114),(.044,w+.004,.005),'steel_dark',4)
    return e.finish('Banded ribbed steel stock, %.2f m cut' % length)


def build_rebar_pickup():
    return rebar_bundle(Machine('rebar_pickup',42,36),1.90)


def build_rebar_lorry():
    return rebar_bundle(Machine('rebar_lorry',42,36),9.50)
