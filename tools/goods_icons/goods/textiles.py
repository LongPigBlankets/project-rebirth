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
    e = Textile('clothing', 2, 19)
    # Tapered twill trousers, pressed creases, raised hems and waistband.
    for hand in (-1,1):
        loops=[]
        for z,start,stop,depth in [(.058,.045,.417,.082),(.404,.042,.428,.122),
                                  (.638,.05,.42,.115),(.83,.04,.441,.128),
                                  (1.43,.004,.44,.145),(1.58,0,.38,.100)]:
            mid=(start+stop)/2
            crease={.404:.23,.638:-.56,.83:-.31,1.43:.35}.get(z,-.26)
            half=(stop-start)/2
            loops.append([(hand*(mid+half*x),depth*y,z) for x,y in
                          [(-1,0),(-.84,-.63),(crease,-1.25),(.68,-.79),(1,-.12),
                           (.87,.58),(.17,.91),(-.72,.75)]])
        e.loft('trouser_leg',loops,'canvas_ochre',1)
        e.oval('turnup',[(hand*.23,0,z,.207,.139) for z in (.025,.104)],'canvas_ochre',2)
    e.oval('seat',[(0,0,1.438,.427,.177),(0,0,1.607,.417,.153),
                   (0,0,1.83,.362,.131)],'canvas_ochre',1)
    e.oval('waistband',[(0,0,1.79,.378,.139),(0,0,1.90,.36,.127)],'canvas_gold',3)
    e.oval('opening',[(0,0,1.899,.329,.099),(0,0,1.903,.329,.099)],'residue_brown',4)
    for hand in [-1,1]:
        e.block('belt_loop',(hand*.219,-.115,1.841),(.053,.04,.137),'canvas_gold',5,.009)
        e.pipe('pocket',[(hand*.278,-.105,1.784),(hand*.38,-.072,1.627)],.007,'residue_brown',1)
    e.pipe('fly',[(0,-.181,1.495),(.067,-.177,1.55),(.07,-.147,1.79)],.007,'residue_brown',1)
    e.pipe('seam',[(0,-.18,1.492),(0,-.146,1.79)],.007,'residue_brown',1)
    for obj in e.k.col.objects:
        obj.data.transform(Matrix.Diagonal((.82,1,1.06,1)))
    # A pair of canvas trainers, with separate soles, collars and laces.
    for j in range(2):
        before=set(e.k.col.objects)
        x=.537+j*.311
        y=-.145-j*.156
        def ring(h,w,d,dy=0):
            return (x,y+dy,h,w,d)
        e.oval('sole',[ring(.01,.117,.362),ring(.063,.135,.377),
                       ring(.079,.13,.37)],'cream',6+3*j)
        e.oval('trainer',[ring(.08,.13,.368),ring(.134,.126,.343),
                          ring(.206,.111,.205,.127),ring(.266,.091,.127,.194)],
               'cream',7+3*j)
        e.oval('collar',[ring(.266,.068,.102,.194),ring(.27,.068,.102,.194)],'alloy_dark',8+3*j)
        for i in range(3):
            e.pipe('lace',[(x+.077*t,y-.167+i*.066,.181+i*.017-.027*t*t)
                           for t in (-1,-.5,0,.5,1)],.012,'milk',12)
        e.turn([o for o in e.k.col.objects if o not in before],(x,y,0),-34)
    return e.finish('Ochre work trousers with belt loops and a pair of laced canvas shoes')


def build_fabric():
    return textile_bolt('fabric','denim','denim_light','denim_dark')


def textile_bolt(good,cloth,edge,shadow,paints=None):
    e=Textile(good,42,16 if good=="fabric" else 24)
    for key,values in (paints or {}).items(): supply_paint(e,key,*values)
    cargo=globals().get('RB_CARGO')
    width=1.04 if cargo else .95
    r=.163 if cargo else .302
    z=r if cargo else .392+r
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
        # A folded length underneath the bolt, turned back on itself twice.
        for j in range(2):
            h=.10+.194*j
            path=[(.30,h-.051),(-.365,h-.051)]
            for i in range(1,17):
                angle=pi*i/16
                path.append((-.365-.051*sin(angle),h-.051*cos(angle)))
            path.append((.361,h+.051))
            if good=='fabric':
                path += [(.397,h+.037),(.415,h),(.404,h-.037),(.361,h-.051)]
            e.loft('fold',[[(-.478,y+.044*ny,a+.044*nz),(.478,y+.044*ny,a+.044*nz),
                            (.478,y-.044*ny,a-.044*nz),(-.478,y-.044*ny,a-.044*nz)]
                           for index,(y,a) in enumerate(path)
                           for t in [(pi+pi*(index-18)/4) if index>18 else min(16,max(0,index-1))*pi/16]
                           for ny,nz in [(sin(t),cos(t))]],cloth,5+j)
        lip=[(-.22,.447),(-.32,.45),(-.4,.44),(-.46,.411),(-.505,.37),(-.54,.314)]
        e.loft('overhang',[[(-.458,y,h),(.458,y,h),(.458,y,h-.058),(-.458,y,h-.058)]
                           for y,h in lip],cloth,7)
        e.pipe('edge', [(-.452,-.547,.32),(.452,-.547,.32)],.006,'cream',7)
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
