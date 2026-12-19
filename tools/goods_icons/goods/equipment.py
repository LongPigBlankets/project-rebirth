"""Equipment and mobile units. Keep world geometry independent of icon framing."""
from math import sin, cos, tau, pi
from mathutils import Vector, Matrix


def build_communications_equipment():
    e=MarketGoods('communications_equipment',25,-16)
    e.block('keyboard',(-.169,0,.052),(1.004,.643,.072),'slate',1,.025)
    e.block('display',(-.169,.286,.416),(1.001,.076,.697),'khaki',2,.022)
    e.block('glass',(-.169,.244,.427),(.921,.018,.567),'navy',3,.007)
    e.rod((-.576,.231,.449),(-.512,.231,.672),.012,'ice',3)
    for j in range(4):
        for i in range(12): e.block('key',(-.562+.071*i,-.066+.063*j,.096),(.063,.057,.019),'char',4,.005)
    e.block('touchpad',(-.169,-.204,.087),(.267,.143,.007),'char',4,.003)
    e.block('radio',(.543,.018,.189),(.181,.139,.376),'slate',5,.026)
    e.pin('aerial',(.596,.03,.547),.018,.366,'char',6)
    for j in range(4): e.block('speaker',(.546,-.054,.233+.022*j),(.133,.009,.009),'char',5)
    for j in range(4):
        e.block('signal',(-.48+.071*j,.228,.231+.047*j),(.047,.008,.087+.094*j),'ice',3,.003)
    for j in range(3):
        e.block('readout',(.029,.227,.542-.075*j),(.317-.074*j,.007,.025),'rolled',3)
    e.block('radio screen',(.543,-.056,.157),(.139,.008,.062),'limegreen',5)
    return e.done('Rugged laptop and hand radio')


def build_drones():
    e=MarketGoods('drones',26,31)
    e.block('body',(0,0,.271),(.273,.549,.162),'paper',1,.067)
    e.oval((0,-.236,.191),(.098,.096,.089),'slate',2)
    e.pin('lens',(0,-.326,.181),.059,.076,'navy',3,'Y')
    for i in (-1,1):
        for j in (-1,1):
            x,y=i*.421,j*.42
            e.rod((0,.121*j,.226),(x,y,.26),.036,'slate',4)
            e.pin('hub',(x,y,.283),.054,.097,'slate',5)
            e.oval((x,y,.346),(.246,.029,.021),'char',6)
            e.rod((.126*i,.16*j,.238),(.217*i,.16*j,.018),.019,'slate',7)
        e.rod((.217*i,-.259,.021),(.217*i,.259,.021),.022,'slate',7)
    if not e.small:
        e.ring('bezel',(0,-.365,.181),(0,1,0),.043,.064,.016,'rolled',3)
        for j in range(4):
            e.block('air intake',(0,.027+j*.047,.352),(.143,.017,.009),'slate',1,.003)
    return e.done('Quadcopter with landing skids and camera')


def build_drill():
    e=MarketGoods('drill',-12)
    supply_paint(e,'tool steel','233344','657183','b4b6b6')
    supply_paint(e,'jaw','273140','536072','919795')
    supply_paint(e,'race','0f1a27','243549','465166')
    supply_paint(e,'tungsten','876e51','cbb69a','ffebbe')
    supply_paint(e,'thread','4a5667','aab2b5','ffebcf')
    supply_paint(e,'shine','ffeac5')
    # Single rock bit, hollow pin above the shoulder, three forged legs.
    boss=e.spin((0,0),[(0,.573),(.227,.573),(.313,.641),(.326,.686),
             (.297,.739),(.221,.758),(.213,.809),(0,.809)],'tool steel',1)
    e.hosts.append(boss.name)
    e.pin('pin',(0,0,.895),.166,.216,'race',2,n=24 if e.small else 64)
    e.pin('collar',(0,0,.781),.231,.059,'jaw',1,n=32 if e.small else 80)
    if e.small:
        for j in range(5):
            e.pin('thread',(0,0,.832+.039*j),.202-.005*j,.019,'thread',2,n=20)
    else:
        sections=[]
        for j in range(257):
            t=j/256
            a=t*tau*5
            sections.append([((r-.021*t)*cos(a),(r-.021*t)*sin(a),.819+t*.177+dz)
                             for r,dz in [(.164,-.018),(.206,-.004),(.206,.006),(.164,.018)]])
        e.loft('helical thread',sections,'thread',2)
        e.ring('pin rim',(0,0,1.004),(0,0,1),.123,.17,.016,'thread',2)
    # A web between each pair of arms carries the shoulder of the head.
    web=[(-.218,.557),(-.184,.688),(-.167,.725),(.167,.725),(.184,.688),
         (.218,.557),(.175,.502),(.115,.569),(-.115,.569),(-.175,.502)]
    for i in range(3):
        bridge=e.loft('shoulder web',[[(x,y,z) for x,z in web] for y in (-.286,-.074)],'jaw',1)
        bridge.data.transform(Matrix.Rotation(i*tau/3,4,'Z'))
        e.hosts.append(bridge.name)
    e.spin((0,0),[(0,.367),(.078,.367),(.116,.456),(.128,.594),(0,.601)],'race',1)
    e.ring('centre jet',(0,0,.409),(0,0,1),.066,.113,.034,'jaw',1)
    for j,a in enumerate([-tau/12,tau*7/12,tau/4]):
        prior=set(e.k.col.objects)
        tag=3+j
        def leg(radius,z,w,d):
            return [(radius+s*d,t*w,z) for s,t in [(-1,-.68),(-.56,-1),(.57,-1),(1,-.62),
                                               (1,.62),(.57,1),(-.56,1),(-1,.68)]]
        jaw=e.loft('forged leg',[leg(*row) for row in [
             (.401,.218,.064,.053),(.412,.25,.127,.071),(.4,.365,.157,.092),
             (.334,.522,.169,.096),(.259,.695,.182,.094),(.182,.742,.151,.081)]],'tool steel',1)
        e.hosts.append(jaw.name)
        jaw.data.materials.append(e.mat('jaw'))
        for face in jaw.data.polygons[2:18]:
            face.material_index=1
        hub=set(e.k.col.objects)
        e.pin('bearing',(0,0,0),.066,.056,'race',tag,'X',20 if e.small else 48)
        e.pin('hub',(.033,0,0),.043,.018,'tool steel',tag,'X',16 if e.small else 40)
        e.layout(hub,(.474,-.078 if j==0 else .078,.333),-.414 if j==0 else .414)
        if not e.small:
            s=-1 if j==0 else 1
            e.pipe('ground edge',[(.485,s*.099,.373),(.431,s*.103,.521),(.347,s*.113,.692)],.012,'shine',1)
        # Tilt each tapered roller inward. The staggered teeth follow its
        # circumference and get narrower towards the nose.
        cutter=set(e.k.col.objects)
        cone=e.spin((0,0),[(0,-.024),(.149,-.024),(.176,.016),(.171,.081),
                   (.144,.156),(.104,.24),(.048,.307),(0,.314)],'race',6+j)
        e.hosts.append(cone.name)
        for row,(z,r,n) in enumerate([(.035,.169,12),(.126,.154,10),(.211,.114,8),(.276,.073,5)]):
            if e.small and row==3: continue
            for i in range(n):
                b=tau*(i+.46*row)/n
                tooth=set(e.k.col.objects)
                w=.034-.003*row
                e.loft('tooth',[[(radius,u*w*f,z+v*.029*f) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                       for radius,f in [(r-.018,1),(r+.042,.74)]],'tungsten',9+j)
                e.layout(tooth,(0,0,0),b)
        e.layout(cutter,(.367,0,.28),-2.197,'Y')
        e.layout(prior,(0,0,0),a)
    if e.small:
        # Keep the established shipping footprint for both vehicle beds.
        verts=[v.co for ob in e.k.col.objects for v in ob.data.vertices]
        front=min(p.y for p in verts)
        back=max(p.y for p in verts)
        floor=min(p.z for p in verts)
        placement=(Matrix.Translation((0,0,.109)) @ Matrix.Scale(.86/(back-front),4) @
                   Matrix.Translation((0,-(back+front)/2,-floor)))
        for ob in e.k.col.objects:
            ob.data.transform(placement)
        for x in (-.491,0,.491):
            e.block('runner',(x,0,.033),(.118,.90,.066),'umber',1)
        for i in range(5):
            e.block('deck',(0,(i-2)*.18,.0875),(1.20,.171,.043),'husk',1)
    else:
        for ob in e.k.col.objects:
            ob.data.transform(Matrix.Diagonal((1.117,1,1,1)))
    return e.done('Single threaded tricone rock bit with three toothed rollers',[1])


def robot_link(e,a,b,width,depth,metal,tag):
    # Tapered casting with broad chamfers and a warm reflection along its spine.
    axis=(Vector(b)-Vector(a)).normalized()
    up=Vector((-axis.z,0,axis.x))
    if up.z<0: up=-up
    profile=[(-1,-.64),(-.69,-1),(.69,-1),(1,-.64),(1,.64),(.69,1),(-.69,1),(-1,.64)]
    body=e.loft('arm casting',[[Vector(a).lerp(Vector(b),t)+up*(w*u)+Vector((0,depth*v,0))
                                 for u,v in profile] for t,w in [(0,width),(.86,width*.89),(1,width*.76)]],metal,tag)
    body.data.materials.append(e.mat('sunlit'))
    for f in body.data.polygons[2:]:
        if (f.index-2)%8==2: f.material_index=1
    e.hosts.append(body.name)


def build_industrial_robots():
    e=MarketGoods('industrial_robots',10,-25)
    supply_paint(e,'enamel orange','862e13','bf4e16','cb601c')
    supply_paint(e,'precision steel','343e4e','505667','78787f')
    supply_paint(e,'sunlit','ffe3b1')
    supply_paint(e,'joint black','101c2c','1a2838','304054')
    n=20 if e.small else 64
    foot=e.spin((.118,0),[(0,.008),(.33,.008),(.33,.053),(.298,.167),(.285,.186),(0,.186)],'precision steel',1)
    e.hosts.append(foot.name)
    for sx in (-1,1):
        for sy in (-1,1):
            x,y=.118+sx*.292,sy*.246
            e.pin('mounting ear',(x,y,.034),.083,.068,'precision steel',1,n=n)
            e.pin('bolt recess',(x,y,.069),.034,.005,'joint black',1,n=n)
    for r,z,h,t in [(.291,.184,.027,'sunlit'),(.278,.209,.038,'joint black'),
                    (.251,.257,.077,'enamel orange'),(.244,.298,.01,'sunlit')]:
        e.pin('slew bearing',(.118,0,z),r,h,t,2,n=n)
    e.block('yoke',(.118,0,.347),(.25,.207,.14),'enamel orange',3,.018)
    a,b,c=(.118,0,.429),(.539,0,1.038),(-.229,0,.903)
    robot_link(e,a,b,.148,.105,'enamel orange',3)
    robot_link(e,b,Vector(c).lerp(Vector(b),.068),.134,.106,'enamel orange',4)
    for j,(p,r) in enumerate([(a,.169),(b,.16)]):
        for y,fac,depth,t in [(0,1,.302,'enamel orange'),(-.158,.954,.043,'joint black'),
                               (-.184,.823,.021,'sunlit'),(-.201,.762,.028,'joint black'),
                               (-.218,.704,.027,'precision steel')]:
            e.pin('pivot',Vector(p)+Vector((0,y,0)),r*fac,depth,t,5+j,'Y',n)
    e.pin('wrist shaft',(-.225,0,.903),.087,.188,'joint black',7,'X',n)
    for x,r,l,t in [(-.222,.136,.068,'joint black'),(-.274,.113,.046,'sunlit'),(-.333,.101,.089,'precision steel')]:
        e.pin('wrist',(x,0,.903),r,l,t,7,'X',n)
    e.block('gripper head',(-.386,0,.882),(.085,.179,.325),'joint black',8,.018)
    for z in (.751,1.008):
        e.block('jaw',(-.525,0,z),(.25,.146,.065),'precision steel',9,.006)
        e.block('polished flat',(-.531,0,z+.032),(.23,.132,.005),'sunlit',9)
    return e.done('Orange articulated manipulator with capped bearings and an open two-finger gripper',[])


def build_medical_robots():
    e=MarketGoods('medical_robots',16,18)
    for x in [-.315,.315]:
        for y in [-.221,.221]: e.pin('wheel',(x,y,.064),.064,.072,'slate',1,'X')
    e.block('base',(.05,0,.155),(.847,.612,.117),'enamel_teal',2,.046)
    e.block('pedestal',(.271,0,.434),(.341,.447,.533),'paper',3,.067)
    for w,h in [(.154,.054),(.054,.154)]: e.block('cross',(.271,-.225,.43),(w,.008,h),'enamel_teal',3)
    e.pin('post',(.254,0,.884),.068,.432,'slate',4)
    e.rod((.366,0,1.091),(-.54,0,1.091),.091,'enamel_teal',5)
    for j in range(2):
        a=Vector((-.526+.672*j,0,1.09))
        b=a+Vector((-.171,0,-.292))
        c=b+Vector((.127-j*.279,0,-.222))
        for p,q in [(a,b),(b,c)]:
            e.rod(p,q,.039,'ice',6)
            e.pin('hinge',p,.083 if p==a else .054,.216,'paper',7,'Y',24)
        e.rod(c,c+(c-b)*.41,.016,'slate',8)
    if not e.small:
        for j in range(4):
            e.block('vent',(.443,.049,.317+j*.043),(.009,.208,.019),'slate',3)
    return e.done('Mobile surgical gantry with articulated instruments')


def build_medical_imaging_equipment():
    e=MarketGoods('medical_imaging_equipment',18,27)
    for x,y,w,t,i in [(0,.218,.683,'ice',1),(0,-.129,.089,'paper',2),(0,-.182,.045,'enamel_teal',3)]:
        e.ring('scanner',(x,y,.723),(0,1,0),.347,.482 if i==3 else .664,w,t,i)
    e.block('foot',(0,.142,.139),(1.067,.812,.254),'slate',4,.036)
    e.block('table',(0,-.719,.222),(.217,.882,.391),'slate',5,.02)
    e.block('couch',(0,-.594,.417),(.407,1.368,.112),'paper',6,.054)
    for hand in [-1,1]:
        e.block('lamp',(.539*hand,-.183,.753),(.043,.021,.138),'enamel_teal',7,.009)
    if not e.small:
        e.ring('second',(-1.32,.084,.613),(0,1,0),.38,.549,.214,'paper',8)
        e.block('bed',(-1.32,-.381,.186),(.322,.887,.128),'ice',9,.024)
        e.block('support',(-1.32,-.381,.093),(.194,.659,.172),'slate',10)
    if not e.small:
        for hand in (-1,1):
            e.block('bed rail',(.204*hand,-.69,.39),(.024,.992,.048),'rolled',6,.01)
            for j in range(3):
                e.pin('key',(.528*hand,-.193,.539+.051*j),.015,.021,'navy',7,'Y')
    return e.done('Imaging gantry and sliding examination couch')


def road_wheel(e,x,y,r,i,hub='slate',tread=False):
    e.pin('tyre',(x,y,r),r,.71*r,'char',i,'X',32)
    s=1 if x>0 else -1
    e.pin('rim',(x+s*.346*r,y,r),.674*r,.057*r,hub,i+1,'X',24)
    e.pin('axle',(x+s*.391*r,y,r),.33*r,.094*r,'char',i+1,'X')
    if not e.small and e.good not in ('pickup_truck','truck','car','military_vehicles'):
        e.ring('rim flange',(x+s*.379*r,y,r),(1,0,0),.586*r,.674*r,.032*r,'rolled',i+1)
        for k in range(6):
            e.pin('hub nut',(x+s*.397*r,y+.456*r*cos(k*tau/6),r+.456*r*sin(k*tau/6)),.064*r,.056*r,'paper',i+1,'X',6)
    if tread:
        for j in range(14):
            a=tau*j/14
            ob=e.block('tread',(0,0,r),(.764*r,.213*r,.106*r),'slate',i)
            ob.data.transform(Matrix.Translation((x,y,r)) @ Matrix.Rotation(a,4,'X'))


def build_agri_forestry_robots():
    e=MarketGoods('agri_forestry_robots',12,-40)
    for name,values in [('olive','425130 84884a a3a665'),('cream','cfa570 ffda9a ffeabd'),
                        ('rubber','0c1826 1c293a 343e4d'),('lug','192435 39424d 616774'),
                        ('sunlit','ffe4b1'),('yellow','b3640b f2a613 ffd246')]:
        supply_paint(e,name,*values.split())
    n=16 if e.small else 48
    e.block('undertray',(-.146,0,.314),(1.303,.628,.185),'rubber',1,.048,True)
    e.block('engine cover',(-.146,0,.465),(1.337,.66,.218),'olive',2,.053,True)
    e.block('bonnet panel',(-.133,0,.569),(1.193,.534,.023),'cream',2,.011)
    for s in (-1,1):
        e.block('lamp housing',(-.811,s*.171,.47),(.036,.192,.112),'rubber',2,.016)
        e.block('lamp',(-.834,s*.171,.47),(.017,.146,.071),'cream',2,.008)
        for i in range(3):
            e.block('vent',(-.131,s*.332,.42+.048*i),(.234,.016,.018),'rubber',2,.006)
        for x in (-.59,.327):
            brow=[(-.232,.344),(-.121,.484),(.121,.484),(.227,.344)]
            e.loft('wheel arch',[[(x+u,s*y,z+h) for y,h in ((.314,0),(.409,0),(.409,.039),(.314,.039))]
                   for u,z in brow],'olive',2)
            e.pin('tyre',(x,s*.322,.231),.223,.171,'rubber',3,'Y',n)
            for i in range(12):
                a=tau*i/12
                ob=e.block('tyre bar',(0,0,.223),(.08,.189,.052),'lug',3)
                ob.data.transform(Matrix.Translation((x,s*.322,.231)) @ Matrix.Rotation(a,4,'Y'))
            for y,r,t in [(.406,.151,'cream'),(.416,.103,'rubber'),(.424,.071,'cream'),(.433,.036,'olive')]:
                e.pin('wheel centre',(x,s*y,.231),r,.012,t,4,'Y',n)
    # Side-facing optical pod on its own turntable.
    e.pin('foot',(-.602,0,.593),.091,.031,'rubber',5,n=n)
    e.pin('mast',(-.602,0,.651),.034,.104,'lug',5,n=n)
    e.block('camera',(-.602,0,.726),(.231,.154,.129),'cream',5,.062)
    e.pin('eye',(-.567,-.076,.726),.047,.021,'rubber',6,'Y',n)
    e.pin('reflection',(-.572,-.09,.734),.018,.008,'cream',6,'Y',n)
    e.pin('turret',(-.149,0,.603),.13,.074,'olive',7,n=n)
    a,b,c,d=(-.149,0,.709),(.043,0,1.165),(.519,0,1.295),(.647,0,1.163)
    for p,q in [(a,b),(b,c),(c,d)]:
        robot_link(e,p,q,.067,.055,'yellow',7)
        e.pin('elbow',p,.086,.138,'yellow',8,'Y',n)
        e.pin('bearing',(p[0],-.074,p[2]),.048,.018,'rubber',8,'Y',n)
        e.pin('cap',(p[0],-.086,p[2]),.032,.014,'yellow',8,'Y',n)
    picker=set(e.k.col.objects)
    e.pin('wrist',(.647,0,1.018),.083,.087,'yellow',9,n=n)
    for s in (-1,1):
        pts=[(.647+s*u,z) for u,z in [(.011,.996),(.085,.976),(.211,.873),(.135,.749),
            (.103,.776),(.139,.866),(.062,.932),(.011,.944)]]
        e.loft('picker jaw',[[(x,y,z) for x,z in pts] for y in (-.034,.034)],'cream',10)
    e.rod((.647,0,.995),(.647,0,.889),.023,'yellow',9)
    supply_paint(e,'apple','771b12','bc2e16','e44421')
    fruit=e.spin((.647,0),[(0,.643),(.047,.62),(.091,.663),(.128,.759),(.113,.822),
                            (.084,.856),(.05,.856),(0,.838)],'apple',11)
    e.hosts.append(fruit.name)
    e.rod((.647,0,.829),(.631,0,.917),.01,'umber',12)
    e.oval((.689,-.032,.884),(.069,.024,.034),'leaf',12,-.394)
    if not e.small:
        e.pipe('skin glint',[(.543,-.066,.752),(.557,-.074,.796),(.581,-.074,.829),(.619,-.069,.839)],.011,'cream',11)
    e.layout(picker,(0,0,d[2]-1.018),0)
    if e.small:
        # Keep the fore-aft load orientation and the existing wheel clearance.
        for ob in e.k.col.objects:
            ob.data.transform(Matrix.Rotation(pi/2,4,'Z') @ Matrix.Diagonal((1,.938,1,1)))
    return e.done('Olive all-terrain harvester with a camera pod and an apple between open jaws',[])
