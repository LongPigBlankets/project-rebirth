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
    supply_paint(e,'brushed','596e84','a3b5bf','d7e0df')
    supply_paint(e,'display','111d36','1e374d','335166')
    supply_paint(e,'led','7cdbcf')
    # Flat brushed-steel doors, bottom freezer and two straight bar handles.
    x=-.322
    goods_rim(e,'insulated cabinet',(x,.034,.763),(.624,.567,1.388),.026,'brushed',1)
    e.block('kick plate',(x,.028,.068),(.584,.57,.088),'slate',3,.012)
    for z,h in [(.305,.438),(.996,.918)]:
        goods_rim(e,'gasket',(x,-.262,z),(.612,.038,h),.015,'char',2)
        goods_rim(e,'door',(x,-.304,z),(.621,.076,h),.021,'brushed',1)
        e.block('edge light',(x-.285,-.343,z),(.013,.005,h-.046),'glint',1)
        low,high=(.188,.452) if h<.5 else (.62,1.241)
        for H in (low,high):
            e.block('steel standoff',(x-.236,-.371,H),(.041,.063,.041),'slate',3,.007)
        e.rod((x-.236,-.403,low-.028),(x-.236,-.403,high+.028),.024,'ice',3)
    goods_rim(e,'temperature panel',(x+.01,-.35,1.258),(.237,.018,.092),.014,'display',3)
    for i in range(3):
        e.block('status light',(x-.058+.046*i,-.361,1.259),(.023,.006,.027),'led',3)
    for dx in (-.22,.036):
        fleet_panel(e,'brushed reflection',[(x+u+dx,-.343,v) for u,v in
                    ((0,.592),(.202,.987),(.226,.987),(.036,.592))],(0,.002,0),'ice',1)
    for j in range(7):
        e.block('condenser fin',(x,.324,.25+.103*j),(.48,.018,.037),'slate',3,.005)
    # Front-loading washing machine, stepped control fascia and a deep glazed porthole.
    x=.319
    goods_rim(e,'washer body',(x,-.073,.515),(.614,.597,.92),.026,'enamel_white',4)
    goods_rim(e,'fascia',(x,-.377,.865),(.604,.026,.15),.014,'brushed',5)
    e.block('selector line',(x,-.391,.802),(.58,.009,.008),'slate',4)
    goods_rim(e,'detergent tray',(x-.197,-.395,.87),(.171,.014,.083),.009,'enamel_white',4)
    e.block('tray grip',(x-.197,-.402,.892),(.139,.014,.017),'slate',4,.005)
    e.pin('selector bezel',(x-.031,-.397,.867),.064,.03,'char',6,'Y',32)
    e.pin('selector',(x-.031,-.419,.867),.052,.023,'ice',6,'Y',32)
    e.rod((x-.03,-.433,.867),(x-.009,-.433,.91),.008,'char',6)
    goods_rim(e,'LCD',(x+.156,-.396,.874),(.211,.019,.087),.009,'display',6)
    for j in range(4):
        e.block('readout',(x+.096+.036*j,-.408,.882),(.016,.006,.031),'led',6)
        e.pin('key',(x+.096+.036*j,-.405,.814),.009,.013,'char',6,'Y',12)
    door=set(e.k.col.objects)
    for y,r,d,tone,label in [(-.39,.262,.042,'char',7),(-.412,.246,.04,'aqua',8),(-.438,.204,.028,'drum',7)]:
        e.pin('door trim',(x,y,.456),r,d,tone,label,'Y',48)
    e.ring('polished rim',(x,-.45,.456),(0,1,0),.17,.194,.022,'rolled',7)
    e.oval((x,-.448,.456),(.176,.053,.176),'drum',7,name='glazed drum')
    e.block('lock',(x+.218,-.449,.456),(.042,.04,.125),'ice',8,.014)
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
    return goods_finish(e,'Brushed steel bottom-freezer fridge and digital front-loading washer',[1,4,7])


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
    e=MarketGoods('furniture',16,23)
    supply_paint(e,'beech','7d492c','cb9155','f2c07b')
    supply_paint(e,'grain','854929','bd7f43','da9552')
    supply_paint(e,'upholstery','173342','28616e','47888f')
    supply_paint(e,'piping','67a4a4')
    supply_paint(e,'cushion','943d1c','df6c22','ffab3e')
    # Flush beech drawer fronts and long metal pulls over a recessed plinth.
    x=-.486
    e.block('carcass',(x,.164,.59),(.685,.508,1.116),'grain',1,.008)
    e.block('top',(x,.164,1.16),(.704,.545,.043),'beech',2,.007)
    e.block('plinth',(x,.17,.053),(.615,.46,.106),'char',1,.006)
    for j in range(4):
        z=.223+.261*j
        e.block('drawer gap',(x,-.098,z),(.656,.028,.261),'char',1,.005)
        e.block('drawer',(x,-.118,z),(.642,.038,.247),'beech',2+j,.005)
        for sign in (-1,1):
            e.block('handle socket',(x+sign*.121,-.154,z+.036),(.022,.05,.025),'slate',5)
        e.block('pull',(x,-.179,z+.036),(.326,.027,.028),'ice',5,.006)
        for k in range(3):
            a=(-1)**(k+j)
            h=z-.098+.078*k
            fleet_panel(e,'veneer',[(x+a*u,-.139,v) for u,v in
                ((.301,h),(.073,h-.009),(-.164+.044*j,h+.005),(.046,h+.004),(.255,h+.012))],
                (0,.003,0),'grain',2+j)
    # Broad square arms, loose back cushion and a single burnt orange throw pillow.
    x=.356
    e.block('base',(x,-.046,.211),(.914,.805,.264),'upholstery',6,.042)
    e.block('back frame',(x,.303,.604),(.939,.23,.954),'upholstery',6,.044)
    back=e.block('loose back',(x,.124,.748),(.752,.267,.742),'upholstery',7,.083)
    back.data.transform(Matrix.Translation((0,.124,.748)) @ Matrix.Rotation(-.115,4,'X')
                        @ Matrix.Translation((0,-.124,-.748)))
    for sign in (-1,1):
        u=x+sign*.39
        e.block('square arm',(u,-.038,.369),(.19,.894,.614),'upholstery',8,.046)
        e.pipe('arm seam',[(u-sign*.067,-.477,.161),(u-sign*.067,-.479,.624),
                (u-sign*.067,-.463,.657),(u-sign*.067,-.421,.669),(u-sign*.067,.183,.669)],.007,'piping',8)
        for y in (-.379,.313):
            e.block('block foot',(u,y,.058),(.119,.113,.116),'char',6,.007)
    e.block('seat',(x,-.194,.419),(.636,.635,.208),'upholstery',9,.058)
    e.pipe('seat welt',[(x-.284,-.494,.446),(x-.244,-.511,.446),
                        (x+.244,-.511,.446),(x+.284,-.494,.446)],.007,'piping',9)
    pillow=e.block('accent pillow',(0,0,0),(.389,.199,.385),'cushion',10,.081)
    pillow.data.transform(Matrix.Translation((x+.081,-.126,.718)) @
                          Matrix.Rotation(-.245,4,'Y') @ Matrix.Rotation(-.27,4,'X'))
    if e.small:
        goods_skid(e,1.71,.99,-.034,[(-.289,-.145,.426,1.187),(.184,-.024,.425,1.128,-.518,.533)])
    return goods_finish(e,'Square teal lounge chair with orange cushion and beech chest',[1,6,7,8])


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
    if e.small:
        # Two 0.074 backs, then the face-up wafer with its bottom touching the stack.
        e.layout(before,(0,.07,2*.074+.081/2),-pi/2,'X')
    else:
        e.layout(before,(-.112,-.362,1.085),-.4,'X')
    return goods_finish(e,'Patterned silicon wafer with index mark and two polished backs',[3])
