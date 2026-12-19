"""Household goods and the wafer. Share the forms between the HUD and physical stock."""
from math import pi, tau, sin, cos
from mathutils import Matrix, Vector


def goods_rim(e,name,centre,size,radius,tone,label):
    """Rounded front profile, with a thin rolled edge on the front and back."""
    x,y,z=centre
    w,d,h=size
    lip=min(radius*.42,d*.30)
    loops=[]
    for dy,inset in [(-d/2,lip),(-d/2+lip,0),(d/2-lip,0),(d/2,lip)]:
        loop=[]
        for i,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(7):
                a=(i+j/6)*pi/2
                loop.append((x+u*(w/2-radius)+cos(a)*(radius-inset),y+dy,
                             z+v*(h/2-radius)+sin(a)*(radius-inset)))
        loops.append(loop)
    return e.loft(name,loops,tone,label)


def goods_finish(e,description,labels):
    info=e.done(description,labels)
    info['stipple']['strength']=.21
    return info


def build_personal_electronics():
    e=MarketGoods('personal_electronics',8,-7)
    supply_paint(e,'cobalt','032b5f','084888','1064a4')
    supply_paint(e,'orange','a63212','df5815','ff8926')
    supply_paint(e,'pad','101b2b','253044','41516a')
    supply_paint(e,'glint','ffe9bf')
    # A padded arched headband, telescoping sliders and two pivoting shells.
    arc=[(.718*cos(a),.095,.845+.795*sin(a)) for a in [pi*j/44 for j in range(45)]]
    e.pipe('padded band',arc,.1,'char',1)
    e.pipe('spring steel',[(x*1.081,.044,.845+(z-.845)*1.081) for x,y,z in arc],.026,'pad',1)
    e.pipe('crown highlight',[(x*1.09,.026,.845+(z-.845)*1.09) for x,y,z in arc[17:40]],.014,'glint',1)
    for s in (-1,1):
        e.block('adjuster',(.716*s,.095,.922),(.158,.203,.193),'rolled',2,.032)
        e.pin('slider',(.716*s,.095,.78),.058,.203,'ice',2)
        before=set(e.k.col.objects)
        e.oval((s*.137,0,0),(.194,.308,.372),'orange',3,name='enamel earcup')
        e.oval((s*.291,0,0),(.059,.17,.223),'amber',3,name='driver cover')
        for offset,r,d,tone in [(0,.36,.057,'char'),(.049,.373,.059,'orange')]:
            e.pin('shell rim',(s*offset,0,0),r,d,tone,3,'X',40)
        e.oval((-s*.095,0,0),(.139,.362,.401),'pad',4,name='ear cushion')
        e.ring('pad bead',(-s*.081,0,0),(1,0,0),.35,.367,.022,'char',4)
        if not e.small:
            for j in range(13):
                a=-1.15+j*.19
                e.rod((-s*.116,-.355*cos(a),.39*sin(a)),(-s*.167,-.314*cos(a+.075),.351*sin(a+.075)),.006,'char',4,8)
        e.pipe('enamel reflection',[(s*.154,-.312*cos(a),.376*sin(a)) for a in (.26,.43,.61,.78,1.02)],.021,'glint',3)
        for obj in set(e.k.col.objects)-before:
            obj.data.transform(Matrix.Diagonal((1.07,1.0,1.09,1)))
        e.layout(before,(s*.63,.064,.422),.306*s,'Y')
    # Tilt the handset across the cups. The screen glints are inlaid flat polygons.
    before=set(e.k.col.objects)
    goods_rim(e,'alloy frame',(0,0,0),(.721,.126,1.36),.121,'ice',5)
    goods_rim(e,'black bezel',(0,-.065,0),(.678,.031,1.308),.097,'char',6)
    goods_rim(e,'display',(0,-.084,.012),(.638,.015,.963),.019,'cobalt',6)
    for coords in [[(-.316,.072),(-.316,.242),(-.072,.489),(.07,.489)],
                   [(-.316,.006),(-.316,.036),(.119,.489),(.159,.489)],
                   [(-.129,-.465),(.316,-.027),(.316,-.122),(-.019,-.465)],
                   [(.032,-.465),(.316,-.166),(.316,-.209),(.088,-.465)]]:
        fleet_panel(e,'reflection',[(x,-.094,z) for x,z in coords],(0,.004,0),'glint',6)
    e.ring('home button',(0,-.084,-.556),(0,1,0),.048,.062,.016,'ice',6)
    e.block('speaker',(0,-.083,.568),(.155,.012,.022),'rolled',6,.005)
    e.pin('camera',(.137,-.087,.568),.017,.012,'rolled',6,'Y')
    e.block('volume rocker',(-.36,0,.26),(.022,.063,.24),'slate',5,.009)
    for obj in set(e.k.col.objects)-before:
        obj.data.transform(Matrix.Diagonal((1.12,1.0,1.03,1)))
    e.layout(before,(-.043,-.402,.745),-.235,'Y')
    return goods_finish(e,'Blue smartphone with orange over-ear headphones',[3,4])


def build_home_appliances():
    e=MarketGoods('home_appliances',8,20)
    supply_paint(e,'enamel_white','859dae','efd9bb','fff2d8')
    supply_paint(e,'aqua','45718b','72b6bc','a4dbd3')
    supply_paint(e,'drum','0c1d37','102643','24496d')
    supply_paint(e,'glint','fff6df')
    # Warm enamel refrigerator with separate door gaskets and a chrome pull on each.
    x=-.322
    goods_rim(e,'insulated cabinet',(x,.034,.763),(.624,.567,1.388),.111,'enamel_white',1)
    e.block('kick plate',(x,.028,.068),(.584,.57,.088),'slate',3,.012)
    for z,h,r in [(.564,.944,.04),(1.252,.402,.105)]:
        goods_rim(e,'gasket',(x,-.262,z),(.612,.038,h),r,'char',2)
        goods_rim(e,'door',(x,-.304,z),(.621,.076,h),r,'enamel_white',1)
        top=z+h/2
        y=-.346
        e.pipe('rolled edge',[(x-.28,y,z-h*.36),(x-.28,y,top-r),
               (x-.276+r*.28,y,top-r*.32),(x-.275+r,y,top-.031),(x+.115,y,top-.031)],.007,'glint',1)
        H=1.157 if h<.5 else .931
        e.pin('latch base',(x-.202,-.35,H),.046,.04,'char',3,'Y')
        e.pin('boss',(x-.202,-.377,H),.036,.023,'ice',3,'Y')
        e.block('tapered handle',(x-.127,-.394,H),(.204,.052,.034),'rolled',3,.016)
        e.block('chrome glint',(x-.132,-.422,H+.009),(.16,.005,.009),'glint',3)
    for j in range(7):
        e.block('condenser fin',(x,.324,.25+.103*j),(.48,.018,.037),'slate',3,.005)
    # Front-loading washing machine, stepped control fascia and a deep glazed porthole.
    x=.319
    goods_rim(e,'washer body',(x,-.073,.515),(.614,.597,.92),.057,'aqua',4)
    goods_rim(e,'fascia',(x,-.377,.865),(.604,.026,.125),.023,'aqua',5)
    e.block('selector line',(x,-.391,.802),(.58,.009,.008),'slate',4)
    e.block('detergent tray',(x-.162,-.395,.87),(.21,.014,.066),'aqua',4,.006)
    e.block('tray grip',(x-.162,-.402,.891),(.174,.012,.013),'glint',4,.005)
    for a,z,r,tone in [(.191,-.398,.051,'char'),(.191,-.417,.041,'ice'),(.075,-.404,.026,'amber'),(.075,-.417,.019,'golden')]:
        e.pin('control',(x+a,z,.867),r,.028,tone,6,'Y',24)
    e.rod((x+.177,-.434,.841),(x+.204,-.434,.897),.006,'char',6)
    if not e.small:
        for j in range(11):
            a=.13+2.87*j/10
            e.pin('index',(x+.191+.069*cos(a),-.393,.867+.069*sin(a)),.003,.009,'char',6,'Y',8)
    door=set(e.k.col.objects)
    for y,r,d,tone,label in [(-.39,.262,.042,'char',7),(-.412,.246,.04,'glint',8),(-.438,.204,.028,'drum',7)]:
        e.pin('door trim',(x,y,.456),r,d,tone,label,'Y',48)
    e.ring('polished rim',(x,-.45,.456),(0,1,0),.17,.194,.022,'rolled',7)
    e.oval((x,-.448,.456),(.176,.053,.176),'drum',7,name='glazed drum')
    e.block('lock',(x+.22,-.451,.456),(.105,.047,.081),'paper',8,.018)
    for a,b,r in [(1.72,2.72,.016),(2.85,3.16,.008)]:
        e.pipe('glass reflection',[(x+.122*cos(t),-.49,.456+.122*sin(t)) for t in
                                  [a+(b-a)*j/12 for j in range(13)]],r,'glint',7)
    for ob in set(e.k.col.objects)-door:
        ob.data.transform(Matrix.Translation((-x*.075,0,-.456*.075+.022)) @ Matrix.Diagonal((1.075,1,1.075,1)))
    e.block('lower seam',(x,-.374,.122),(.595,.012,.012),'rolled',4)
    for j in range(5):
        e.block('vent',(x,.228,.153+j*.032),(.316,.012,.014),'slate',4)
    for x,y in ((-.322,.021),(.319,-.073)):
        for i in (-1,1):
            for j in (-1,1):
                e.pin('rubber foot',(x+i*.243,y+j*.227,.039),.038,.078,'char',3)
    if e.small:
        goods_skid(e,1.29,.85,-.083,[(-.221,-.349,.324,1.459),(.219,-.504,.24,.977)])
    return goods_finish(e,'Cream refrigerator with chrome pulls and turquoise front-loading washer',[1,4,7])


def goods_skid(e,width,depth,y,bands):
    """Shared pallet runners and straps for full-size household sets."""
    for x in (-.423*width,0,.423*width):
        e.block('runner',(x,y,-.068),(.085,depth,.076),'umber',9,.005)
    for i in range(6):
        e.block('deck board',(0,y+(i-2.5)*depth/6,-.015),(width,depth/6-.012,.03),'husk',9,.003)
    for x,front,rear,top,*seat in bands:
        # A stepped strap can turn across the chair cushion before dropping to the deck.
        buckle_y,seat_z=seat if seat else (front,-.04)
        for pos in (front,rear):
            base=seat_z if pos==front else -.04
            e.block('webbing',(x,pos,(top+base)/2),(.033,.008,top-base),'navy',9)
        e.block('strap',(x,(front+rear)/2,top),(.033,rear-front+.008,.009),'navy',9)
        if seat:
            e.block('seat restraint',(x,(front+buckle_y)/2,seat_z),(.033,front-buckle_y+.009,.01),'navy',9)
            e.block('seat restraint',(x,buckle_y,(seat_z-.04)/2),(.033,.009,seat_z+.04),'navy',9)
        e.block('tensioner',(x,buckle_y-.009,.222),(.052,.019,.069),'rolled',9)
        e.block('buckle',(x,buckle_y-.02,.222),(.036,.012,.028),'golden',9)


def build_furniture():
    e=MarketGoods('furniture',17,30)
    supply_paint(e,'mustard','41425a','d68513','f9ad1d')
    supply_paint(e,'welt','a04b0e','b15e0d','da8b19')
    supply_paint(e,'walnut','4c261d','8f4422','be6c30')
    supply_paint(e,'grain','65291b','9d4826','c36832')
    supply_paint(e,'piping','ffe19c')
    # Three-drawer walnut chest, with inset fronts, grain and brass pulls.
    x=-.486
    e.block('carcass',(x,.164,.65),(.667,.508,.979),'walnut',1,.023)
    e.block('top',(x,.164,1.152),(.714,.567,.061),'grain',2,.016)
    e.block('kick rail',(x,.164,.161),(.678,.514,.057),'umber',1,.008)
    for j in range(3):
        z=.346+.307*j
        e.block('drawer gap',(x,-.098,z),(.62,.028,.302),'char',1,.012)
        e.block('drawer',(x,-.118,z),(.603,.038,.286),'grain',2+j,.009)
        for s in (-1,1):
            e.pin('handle socket',(x+s*.063,-.146,z+.032),.018,.034,'amber',5,'Y')
        e.pipe('brass pull',[(x-.063,-.172,z+.029),(x-.059,-.181,z+.006),
                (x+.059,-.181,z+.006),(x+.063,-.172,z+.029)],.013,'paper',5)
        for k in range(4):
            a=(-1)**(k+j)
            h=z-.108+.063*k
            fleet_panel(e,'wood grain',[(x+a*u,-.139,v) for u,v in
                ((.292,h),(.073,h-.012),(-.164+.044*j,h+.006),(.046,h+.004),(.255,h+.018))],
                (0,.003,0),'walnut',2+j)
    fleet_panel(e,'polished edge',[(x+u,y,1.187) for u,y in
                 ((-.324,-.104),(.205,-.104),(-.282,-.079),(-.324,.315))],(0,0,-.006),'piping',2)
    for j in range(4):
        e.oval((x+.06*cos(j*2),.005+.092*j,1.183),(.19-.025*j,.011,.002),'walnut',2,name='growth ring')
    # Curved upholstered back, piping, plump seat and rolled arms.
    x=.356
    e.block('base',(x,-.046,.242),(.879,.805,.224),'mustard',6,.056)
    back=[]
    for y,r in ((.106,.82),(.122,.97),(.165,1),(.318,1),(.363,.94),(.378,.84)):
        back.append([(x+.467*r*math.copysign(abs(cos(a))**.46,cos(a)),
                      y+.066*sin(a),.674+.448*r*math.copysign(abs(sin(a))**.48,sin(a)))
                     for a in (tau*k/48 for k in range(48))])
    cushion=e.loft('buttoned back',back,'mustard',7)
    for f in cushion.data.polygons: f.use_smooth=True
    e.pipe('sunlit seam',[(x-.395,.157,.942),(x-.355,.158,1.007),(x-.291,.163,1.056),
                           (x-.198,.177,1.076),(x+.059,.206,1.106)],.012,'piping',7)
    for s in (-1,1):
        u=x+s*.145
        e.pin('tuft',(u,.115,.796),.026,.034,'welt',8,'Y')
        e.pin('button',(u,.094,.796),.014,.015,'paper',8,'Y')
        for a in (.32,2.25,3.48,5.39):
            e.rod((u,.108,.796),(u+.091*cos(a),.126+.017*sin(a),.796+.106*sin(a)),.004,'welt',7,8)
        u=x+s*.398
        e.block('arm panel',(u,-.058,.393),(.162,.806,.508),'mustard',8,.057)
        pad=e.block('bolster',(u,-.062,.61),(.231,.813,.249),'mustard',8,.097)
        for f in pad.data.polygons: f.use_smooth=True
        goods_rim(e,'rolled end',(u,-.46,.583),(.18,.038,.221),.085,'welt',8)
        goods_rim(e,'arm pad',(u,-.477,.578),(.159,.028,.208),.075,'mustard',8)
        e.pipe('arm piping',[(u-.012,-.449,.694),(u-.014,-.391,.73),(u-.015,-.13,.731)],.009,'piping',8)
    seat=e.block('seat',(x,-.195,.409),(.685,.623,.23),'mustard',9,.091)
    for f in seat.data.polygons: f.use_smooth=True
    fleet_panel(e,'seat glint',[(x+u,y,.526) for u,y in
                ((-.267,-.427),(.189,-.411),(-.036,-.372),(.014,-.348),(-.214,-.365))],
                (0,0,-.009),'piping',9)
    e.pipe('seat welt',[(x-.315,-.477,.417),(x-.264,-.506,.417),
                        (x+.264,-.506,.417),(x+.315,-.477,.417)],.006,'piping',9)
    for cx,cy,w,d in ((-.486,.164,.271,.196),(x,-.06,.371,.329)):
        for s in (-1,1):
            for t in (-1,1):
                e.loft('tapered leg',[[(cx+s*(w+shift)+r*a,cy+t*(d+shift)+r*b,z)
                      for a,b in ((1,1),(-1,1),(-1,-1),(1,-1))]
                      for z,r,shift in ((0,.028,.02),(.172,.054,0))],'walnut',1)
    if e.small:
        goods_skid(e,1.71,.99,-.034,[(-.325,-.145,.426,1.187),(.355,.058,.45,1.128,-.518,.533)])
    return goods_finish(e,'Golden buttoned armchair with walnut chest of drawers',[1,6,7,8])


def build_silicon_wafer():
    e=MarketGoods('silicon_wafer',9,41)
    supply_paint(e,'silicon','425170','8193b5','bec7df')
    supply_paint(e,'wafer_light','fff1c8')
    # Two polished backs under the patterned wafer.
    for i in range(2):
        z=.037+i*.074
        x=.046-.028*i
        e.pin('polished back',(x,.07,z),1,.074,'silicon',i+1,n=96)
        e.pin('rolled edge',(x,.07,z-.031),1.002,.011,'char',i+1,n=96)
        for a in (-.76,-.53):
            e.pipe('edge glint',[(x+cos(a+q*.022),.07+sin(a+q*.022),z) for q in range(5) ],.021,'wafer_light',i+1)
    before=set(e.k.col.objects)
    e.pin('wafer',(0,0,0),1,.081,'silicon',3,'Y',96)
    e.pin('mask',(0,-.042,0),.98,.009,'char',4,'Y',96)
    # The interference colours are a set of contiguous chords. Keep the die grid
    # separate so the lines remain continuous across adjacent colour bands.
    colours=['ffc136','ff8b26','eb5943','cb388e','994acf','635bd5','3976dd','279eef','00b7c2','028c9e']
    for j,colour in enumerate(colours):
        tone='spectrum_'+str(j)
        supply_paint(e,tone,colour)
        a,b=math.asin(-1+.2*j),math.asin(-1+.2*(j+1))
        arc=[a+(b-a)*k/12 for k in range(13)]
        strip=[]
        for side in (1,-1):
            for t in (arc if side==1 else reversed(arc)):
                if side<0 and abs(cos(t))<.0001: continue
                u=.968*side*cos(t)
                v=.968*sin(t)
                strip.append((u*.8-v*.6,-.05,u*.6+v*.8))
        fleet_panel(e,'diffraction band',strip,(0,.004,0),tone,4)
    for j in range(-6,7):
        offset=.144*j
        length=2*math.sqrt(.968**2-offset**2)
        e.block('street',(offset,-.054,0),(.011,.006,length),'char',4)
        e.block('street',(0,-.054,offset),(length,.006,.011),'char',4)
    e.ring('polished bevel',(0,-.048,0),(0,1,0),.982,.996,.009,'ice',3)
    for triangle in [((-.859,.353),(-.611,.697),(-.091,.915)),((-.769,.293),(-.477,.684),(-.434,.69)),
                     ((.386,-.822),(.683,-.603),(.827,-.314))]:
        fleet_panel(e,'specular cut',[(x,-.06,z) for x,z in triangle],(0,.006,0),'wafer_light',4)
    e.block('index mark',(0,-.057,-.955),(.114,.012,.062),'char',4)
    e.block('flat',(0,-.065,-.971),(.079,.009,.044),'ice',4)
    # Counter the apparent skew from the oblique camera.
    for ob in set(e.k.col.objects)-before:
        ob.data.transform(Matrix.Rotation(-.143,4,'Y'))
    e.layout(before,(-.112,-.362,1.085),-.4,'X')
    return goods_finish(e,'Patterned silicon wafer with index mark and two polished backs',[3])
