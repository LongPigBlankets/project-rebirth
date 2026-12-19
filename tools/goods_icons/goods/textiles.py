"""Illustrated textiles and their full-size cargo forms."""
from math import cos, sin, pi


class Textile(Machine):
    def finish(self, description):
        if not self.hosts:
            self.hosts.append(self.k.col.objects[0].name)
        return super().finish(description)

    def oval(self, name, rings, paint, label, sides=20):
        return self.loft(name, [[(x+w*cos(i*2*pi/sides),y+d*sin(i*2*pi/sides),z)
                                 for i in range(sides)] for x,y,z,w,d in rings],paint,label)


def build_clothing():
    e=MarketGoods('clothing',18,1)
    supply_paint(e,'twill','6f3b1f','ae6c33','d69a44')
    supply_paint(e,'topstitch','8d5024','dc9c43','ffce70')
    supply_paint(e,'suede','927860','dfc8ab','fff3d7')
    supply_paint(e,'rubber sole','93816c','e1d3b9','fff5e2')
    # Pressed trousers. Shift the front ridge either side of the knee and
    # let both inner seams meet at the base of the fly.
    for hand in (-1,1):
        loops=[]
        for z,start,stop,depth,crease in [
                (.08,.034,.348,.092,-.35),(.11,.034,.348,.095,-.34),
                (.646,.031,.357,.123,.111),(.773,.027,.354,.116,.38),
                (.815,.026,.354,.121,.32),(.933,.024,.353,.12,-.26),
                (1.19,.014,.357,.143,-.43),(1.369,-.014,.357,.15,-.18),
                (1.499,-.047,.347,.145,.17),(1.553,-.038,.333,.122,.25)]:
            mid,half=(start+stop)/2,(stop-start)/2
            loops.append([(hand*(mid+half*x),depth*y,z) for x,y in [
                (-1,0),(-.97,-.57),(-.84,-.84),(crease-.047,-1.17),
                (crease,-1.21),(crease+.044,-1.17),(.81,-.86),(.98,-.54),
                (1,-.045),(.9,.68),(.55,.94),(-.46,.87),(-.93,.64)]])
        e.soft_loft('pressed leg',loops,'twill',1,1)
        e.loft('stitched hem',[[(hand*.191+.158*cos(a),.106*sin(a),z) for a in
                [tau*k/40 for k in range(40)]] for z in [.061,.115]],'twill',1)
        e.pipe('hem stitch',[(hand*.191+.155*cos(a),.108*sin(a),.11) for a in
                [pi+k*pi/24 for k in range(25)]],.005,'topstitch',1)
    def waist(z,w,d):
        return [(w*cos(a),d*sin(a),z) for a in [tau*k/48 for k in range(48)]]
    e.soft_loft('seat',[waist(*row) for row in [(1.31,.195,.09),(1.4,.36,.187),
                (1.567,.35,.174),(1.714,.301,.107)]],'twill',1)
    e.loft('waistband',[waist(1.672,.321,.137),waist(1.769,.305,.128)],'topstitch',2)
    e.loft('opening',[waist(1.77,.276,.107),waist(1.773,.276,.107)],'umber',2)
    for hand in [-1,1]:
        e.block('belt loop',(hand*.176,-.113,1.712),(.046,.039,.116),'topstitch',3,.007)
        e.pipe('pocket welt',[(hand*.251,-.099,1.664),(hand*.289,-.106,1.588),
                              (hand*.337,-.093,1.494)],.01,'umber',1)
    e.pipe('fly',[(0,-.181,1.409),(.062,-.18,1.462),(.062,-.166,1.677)],.008,'umber',1)
    e.pipe('placket',[(0,-.188,1.409),(0,-.166,1.627),(0,-.146,1.767)],.009,'umber',1)
    e.pin('brass button',(.038,-.14,1.718),.016,.01,'umber',2,'Y')

    # Allow room at the cuffs for a straight trouser cut.
    for ob in e.k.col.objects:
        ob.data.transform(Matrix.Diagonal((1.067,1,1,1)))
    # Low canvas lace-ups with an inset opening, tongue, eye stays and a welt.
    for j in range(2):
        before=set(e.k.col.objects)
        label=4+j*3
        def section(h,w,d,dy):
            return [(w*cos(a)*(1-.115*sin(a)),dy+d*sin(a),h) for a in [i*tau/48 for i in range(48)]]
        e.loft('gum sole',[section(*r) for r in [(.008,.113,.335,0),(.021,.132,.354,0),
               (.064,.137,.358,0),(.073,.131,.351,0)]],'rubber sole',label)
        e.soft_loft('canvas upper',[section(*r) for r in [(.056,.132,.355,0),
            (.149,.133,.347,.002),(.179,.129,.291,.034),(.195,.12,.205,.093),
            (.282,.112,.153,.169),(.294,.109,.146,.184),(.294,.086,.118,.185),
            (.253,.084,.116,.186)]],'suede',label+1)
        e.loft('lining',[section(.27,.074,.096,.182),section(.287,.084,.105,.182)],'char',label+2)
        e.pipe('toe seam',[(.12*cos(a),-.213+.035*sin(a),.106-.059*sin(a))
                           for a in [pi+k*pi/24 for k in range(25)]],.006,'paper',label+1)
        e.pipe('quarter seam',[(.097,.241,.264),(.125,.112,.132),(.126,.018,.092)],.006,'husk',label+1)
        for index,(y,z) in enumerate([(-.166,.19),(-.112,.206),(-.064,.23),(-.013,.256)]):
            for side in (-1,1):
                e.pin('eyelet',(side*.066,y,z-.024),.014,.008,'umber',label+1,n=20)
            e.pipe('lace',[(.071*t,y+.019*t,z+.01-.034*t*t) for t in (-1,-.5,0,.5,1)],
                   .011,'milkwhite',10)
        for ob in set(e.k.col.objects)-before:
            ob.data.transform(Matrix.Scale(1.13,4))
        e.layout(before,(.714+j*.263,-.105-j*.182,.061),-.687)
    return finish_outfit(e,'Pressed ochre trousers with topstitched hems, belt loops and cream canvas lace-ups',[1,5,8],1.114)


def build_fabric():
    return textile_bolt('fabric','denim','denim_light','denim_dark')


def textile_bolt(good,cloth,edge,shadow,paints=None):
    e=Textile(good,42,16 if good=="fabric" else 24)
    for key,values in (paints or {}).items(): supply_paint(e,key,*values)
    cargo=globals().get('RB_CARGO')
    width=1.04 if cargo else .95
    r=.163 if cargo else .302
    z=r if cargo else .385+r
    e.pin('bolt',(0,0,z),r,width-.012,cloth,1,'X',64)
    for sign in (-1,1):
        x=sign*(width/2-.005)
        e.pin('selvedge',(x,0,z),r,.01,edge,1,'X',64)
        e.pin('roll_end',(x+sign*.0035,0,z),r*.95,.004,cloth if cargo else edge,1,'X',48)
        # A winding seam seen on both end faces.
        n=84 if not cargo else 42
        spiral=[]
        for i in range(n+1):
            angle=i*4.3*pi/n-.94
            radius=r*(.045+.875*i/n)
            spiral.append((x+sign*.0055,radius*cos(angle),z+radius*sin(angle)))
        e.pipe('winding',spiral,r*(.089 if good=='fabric' and not cargo else .045 if not cargo else .027),shadow,2)
        if good=='fabric' and not cargo:
            e.pipe('woven_rim',[(a+sign*.019,b,c+.024) for a,b,c in spiral],.012,'denim_light',2)
        if cargo:
            band_x=sign*.322
            e.ring('binding',(band_x,0,z),(1,0,0),r-.004,r+.002,.038,'cream',3)
            e.block('clasp',(band_x,0,z+r),(.05,.055,.009),'tin_gold',4)
    if not cargo:
        if good=='fabric':
            for sign in (-1,1):
                e.ring('piping',(sign*.44,0,z),(1,0,0),r-.003,r+.003,.023,'cream',3)
            e.loft('selvedge_glint',[
                [(x,-r*cos(a),z+r*sin(a)) for a in (.77-w,.77,.77+w)]
                for x,w in [(-.42,.087),(-.36,.098),(.18,.006)]],'cream',1)
        # Follow one continuous strip through the two front folds and the return
        # behind them. Its rolled end rests on the top face without a loose flap.
        loops=[]
        for j in range(3):
            sign=1 if j%2==0 else -1
            for i in range(17):
                t=pi*i/16
                y=-sign*(.356+.049*sin(t))
                h=.094+.098*j-.049*cos(t)
                dy,dz=.045*sin(t),.045*sign*cos(t)
                loops.append([(-.478,y+dy,h+dz),(.478,y+dy,h+dz),
                              (.478,y-dy,h-dz),(-.478,y-dy,h-dz)])
        e.loft('continuous fold',[[(-.478,.345,.090),(.478,.345,.090),
                                  (.478,.345,0),(-.478,.345,0)]]+loops+[
                                 [(-.478,.345,.296),(.478,.345,.296),
                                  (.478,.345,.386),(-.478,.345,.386)]],cloth,5)
        e.pipe('fold glint',[(-.44,-.419,.359),(-.26,-.419,.359),(-.11,-.419,.359)],.007,'cream',5)
    return e.finish(good+' fabric bolt with a wound end and folded selvedges')


def build_thread():
    e=Textile('thread',0,23)
    cargo=globals().get('RB_CARGO')
    # The oak spool has a through bore and is slightly fuller near the flanges.
    radius=.074 if cargo else .395
    height=.217 if cargo else 1.01
    def spool(x,y,z):
        return (x*radius,y*radius,z*height)
    for h in (.052,.948):
        e.ring('cheek',spool(0,0,h),(0,0,1),radius*.315,radius,height*.104,'cork',1)
        e.ring('lip',spool(0,0,h+.028),(0,0,1),radius*.323,radius*1.005,height*.033,'canvas_gold',1)
    e.ring('bore',spool(0,0,.5),(0,0,1),radius*.285,radius*.374,height*.975,'residue_brown',2)
    def profile(t):
        return .607+.19*(2*t-1)**4
    e.oval('wind',[(0,0,height*(.102+.796*t/16),radius*profile(t/16),radius*profile(t/16))
                   for t in range(17)],'thread_red',3,20 if cargo else 54)
    # One continuous darker strand crossing the red thread.
    points=[]
    for i in range(201):
        t=i/200
        a=2*pi*4.65*t+.7
        points.append(spool(profile(t)*cos(a),profile(t)*sin(a),.102+.796*t))
    if not cargo:
        e.pipe('strand',points,.005,'enamel_wine',3)
        end=[]
        for p,q,r,s in [((.155,-.24,.209),(.48,-.35,.171),(.703,-.35,.115),(.703,-.512,.037)),
                        ((.703,-.512,.037),(.703,-.892,.018),(-.292,-.509,.018),(-.682,-.844,.018))]:
            for i in range(0 if not end else 1,33):
                t=i/32
                end.append(tuple((1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d
                                 for a,b,c,d in zip(p,q,r,s)))
        e.pipe('loose_thread',end,.014,'thread_red',4)
    else:
        # Place the first spool in a lined, open wooden box. The game repeats
        # this mesh at the other five seats according to the amount loaded.
        for obj in e.k.col.objects:
            obj['cargo_piece']='Spool'
            obj.data.transform(Matrix.Translation((-.158,.113+height/2,.098)) @ Matrix.Rotation(pi/2,4,'X'))
        def slat(name,centre,dims,tone='pallet_wood'):
            ob=e.block(name,centre,dims,tone,5)
            ob['cargo_piece']='Box'
        for side in (-1,1):
            slat('runner',(side*.169,0,-.021),(.046,.476,.042),'enamel_brown')
        slat('floor',(0,0,.011),(.53,.495,.022),'tin_gold')
        for side in (-1,1):
            for j in range(2):
                h=.045+.047*j
                slat('side',(side*.258,0,h),(.019,.497,.045))
                slat('end',(0,side*.239,h),(.496,.018,.045))
            for end in (-1,1):
                slat('post',(side*.257,end*.234,.063),(.026,.032,.126),'enamel_brown')
            slat('divider',(side*.079,0,.049),(.006,.452,.055),'cork')
        slat('rail',(0,0,.043),(.49,.007,.042))
    return e.finish('Vermilion thread wound on a pierced wooden spool with a trailing strand')


def build_wool():
    e=Textile('wool',0,21)
    cargo=globals().get('RB_CARGO')
    centre=Vector((0,0,.55))
    e.part(e.k.sphere('yarn_core',*centre,.421,e.mat('yarn_dark')),1,True)
    # Wind a continuous spiral around the core. Two crossing bands are wound
    # around different axes so the yarn reads as a ball from high camera angles.
    def winding(name,angle,radius,turns,sweep,width,paint,label):
        samples=turns*(18 if cargo else 64)
        axis=Matrix.Rotation(angle,3,'Y')
        pts=[]
        for i in range(samples+1):
            t=i/samples
            lat=(2*t-1)*sweep
            lon=t*turns*2*pi+pi/2
            p=Vector((cos(lat)*cos(lon),cos(lat)*sin(lon),sin(lat)))
            pts.append(centre+axis@p*radius)
        ob=e.k.sweep(name,pts,width,e.mat(paint),seg=6 if cargo else 12)
        e.part(ob,label)
    winding('yarn',-.53,.425,10,1.17,.053,'yarn_teal',1)
    winding('wrap',.86,.466,3,.298,.049,'yarn_teal',2)
    winding('cross',-.79,.489,2,.181,.049,'yarn_high',3)
    if not cargo:
        # A length of unspun fleece lies beside the ball in the inventory icon.
        for j,(x,y,z,r) in enumerate([(-.47,-.345,.274,.211),(-.63,-.378,.294,.137),
            (-.529,-.367,.442,.134),(-.352,-.402,.352,.177),(-.229,-.39,.265,.139),
            (-.575,-.433,.197,.139),(-.35,-.47,.202,.147)]):
            e.part(e.k.sphere('fleece',x+.075,y,z,r,e.mat('cream')),5)
        for j in range(3):
            locks=[]
            for i in range(24):
                t=i/23
                r=.006+.066*sin(t*pi*.85)
                locks.append((-.497+j*.129+.029*sin(t*9+j),-.559+.071*t*t,
                              .022+.366*t+.022*sin(j),r,r))
            e.oval('lock',locks,'cream',5,10)
        tail=[]
        for i in range(30):
            t=i/29
            tail.append((.27+.161*sin(t*3.25),-.162-.20*t,.317-.268*t+.044*cos(1.5*pi*t)))
        e.pipe('yarn_tail',tail,.034,'yarn_high',3)
    return e.finish('Teal yarn with crossed windings and a tuft of cream fleece')
