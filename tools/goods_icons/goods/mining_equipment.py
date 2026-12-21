"""Pneumatic tricone assembly. The original bit geometry comes from Rebirth 7273005."""
from math import sin, cos, pi, tau
from mathutils import Matrix, Vector


def build_mining_equipment():
    e=MarketGoods('mining_equipment',0)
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
    e.pin('pin',(0,0,.895),.166,.216,'race',2,n=18 if e.small else 64)
    e.pin('collar',(0,0,.781),.231,.059,'jaw',1,n=20 if e.small else 80)
    if e.small:
        for j in range(4):
            e.pin('thread',(0,0,.832+.039*j),.202-.005*j,.019,'thread',2,n=16)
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
        e.pin('bearing',(0,0,0),.066,.056,'race',tag,'X',12 if e.small else 48)
        e.pin('hub',(.033,0,0),.043,.018,'tool steel',tag,'X',12 if e.small else 40)
        e.layout(hub,(.474,-.078 if j==0 else .078,.333),-.414 if j==0 else .414)
        s=-1 if j==0 else 1
        e.pipe('ground edge',[(.485,s*.099,.373),(.431,s*.103,.521),(.347,s*.113,.692)],.012,'shine',1)
        # Tilt each tapered roller inward. The staggered teeth follow its
        # circumference and get narrower towards the nose.
        cutter=set(e.k.col.objects)
        cone=e.spin((0,0),[(0,-.024),(.149,-.024),(.176,.016),(.171,.081),
                   (.144,.156),(.104,.24),(.048,.307),(0,.314)],'race',6+j)
        e.hosts.append(cone.name)
        for row,(z,r,n) in enumerate([(.035,.169,12),(.126,.154,10),(.211,.114,8),(.276,.073,5)]):
            if e.small:
                n=(8,7,6,4)[row]
            for i in range(n):
                b=tau*(i+.46*row)/n
                tooth=set(e.k.col.objects)
                w=.034-.003*row
                e.loft('tooth',[[(radius,u*w*f,z+v*.029*f) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                       for radius,f in [(r-.018,1),(r+.042,.74)]],'tungsten',9+j)
                e.layout(tooth,(0,0,0),b)
        e.layout(cutter,(.367,0,.28),-2.197,'Y')
        e.layout(prior,(0,0,0),a)
    # Index the bit around the spindle for a readable cluster of rollers.
    e.layout(set(),(0,0,0),-.205)
    for ob in e.k.col.objects:
        ob.data.transform(Matrix.Diagonal((1.095,1.095,1,1)))
    # The collar seats on the threaded connection. Everything up to the air
    # inlet shares the head's local Z axis, including the drive spindle.
    supply_paint(e,'ram','4a586a','abb1b2','ffefcf')
    supply_paint(e,'housing','99430c','f8a60a','ffdd62')
    supply_paint(e,'brass tip','85461e','d89431','ffe09a')
    supply_paint(e,'rubber hose','0c1728','1b293b','475465')
    def axial(name,z0,z1,r,paint,tag,facets=64):
        return e.pin(name,(0,0,(z0+z1)/2),r,z1-z0,paint,tag,n=min(facets,16) if e.small else facets)
    collar=e.loft('hex drive coupling',[
        [(r*cos(i*tau/6),r*sin(i*tau/6),z) for i in range(6)]
        for z,r in [(.954,.217),(.984,.238),(1.087,.225),(1.112,.172)]],'tool steel',12)
    e.hosts.append(collar.name)
    axial('drive shaft',1.098,1.495,.127,'ram',13)
    axial('oil seal',1.451,1.504,.151,'race',14)
    axial('bearing sleeve',1.471,1.511,.174,'thread',15)
    axial('motor face',1.496,1.564,.256,'tool steel',16)
    axial('flange gasket',1.548,1.58,.262,'race',17)
    for i in range(6):
        a=(i+.25)*tau/6
        x,y=.213*cos(a),.213*sin(a)
        e.pin('seat',(x,y,1.489),.034,.018,'race',18,n=10 if e.small else 32)
        e.pin('cap bolt',(x,y,1.474),.026,.021,'thread',19,n=6)
    body=e.spin((0,0),[(0,1.561),(.254,1.561),(.274,1.592),
         (.274,1.636),(.263,1.645),(.263,1.929),(.247,1.966),
         (.202,1.994),(0,1.994)],'housing',20)
    e.hosts.append(body.name)
    axial('rear gasket',1.981,2.008,.208,'race',21)
    axial('rear plate',2.005,2.039,.193,'jaw',22)
    # Rounded exhaust slots wrap around the housing. Shallow raised ribs
    # protect the motor when the drill is laid on its side.
    for i in range(12):
        prior=set(e.k.col.objects)
        if i%4==0:
            e.block('motor rib',(.262,0,1.78),(.033,.066,.303),'housing',20,0 if e.small else .014)
        else:
            e.block('exhaust recess',(.259,0,1.784),(.021,.043,.201),'race',21,0 if e.small else .010)
        e.layout(prior,(0,0,0),i*tau/12-.36)
    # Swivel, brass union and crimp ferrule on the supply hose.
    axial('air socket',2.031,2.069,.125,'race',23)
    axial('brass hex',2.054,2.117,.115,'brass tip',24,6)
    axial('coupling',2.102,2.208,.079,'brass tip',25)
    for z in (2.127,2.185):
        axial('ferrule',z,z+.018,.091,'brass tip',24)
    # Only the supply end is fitted. Leave a clear gap to the tricone head.
    hose=[]
    def arc(a,b,c,d):
        a,b,c,d=map(Vector,(a,b,c,d))
        steps=7 if e.small else 32
        for j in range(steps):
            u=j/steps
            hose.append(a*(1-u)**3+b*3*(1-u)**2*u+c*3*(1-u)*u*u+d*u**3)
    pose=Matrix.Rotation(.675,4,'Y') @ Matrix.Rotation(-.556,4,'X')
    if e.small:
        pose=Matrix.Rotation(-.22,4,'Z') @ Matrix.Rotation(-pi/2-.189,4,'X')
        # Let the unplugged fitting lie flat on the same ground as the drill.
        floor=min((pose@v.co).z for ob in e.k.col.objects for v in ob.data.vertices)
        normal=pose.to_3x3().transposed()@Vector((0,0,1))
        axis=Vector((0,-normal.z,normal.y))
        start=Vector((.65,0,1.25))
        start.y=(floor+.081-normal.z*start.z)/normal.y
    else:
        # Angle the open socket slightly towards the inventory camera.
        start=Vector((.705,-.038,1.24))
        axis=Vector((-.05,-.22,-1)).normalized()
    bend=Vector((.489,.07,2.04))
    arc((0,0,2.2),(0,0,2.54),(.398,.035,2.391),bend)
    arc(bend,(.58,.105,1.689),start-axis*.345,start)
    hose.append(start)
    e.pipe('air supply hose',hose,.054,'rubber hose',26)
    # Build the quick release on the end tangent so the socket follows both poses.
    prior=set(e.k.col.objects)
    axial('hose crimp',-.022,.048,.065,'tool steel',23)
    axial('union hex',.043,.103,.084,'brass tip',24,6)
    axial('socket sleeve',.097,.174,.077,'brass tip',25)
    axial('socket rim',.157,.188,.081,'thread',23)
    axial('open bore',.186,.190,.052,'race',26)
    fitting=Matrix.Translation(start) @ axis.to_track_quat('Z','Y').to_matrix().to_4x4()
    for ob in set(e.k.col.objects)-prior:
        ob.data.transform(fitting)
    for ob in e.k.col.objects:
        ob.data.transform(pose)
    info=e.done('Pneumatic rock drill with three toothed rollers, shaft, motor and free air coupling',[1,16,20,26])
    # Twenty-six component masks must fit in the 8-bit ink pass.
    info['outline']['id_step']=8
    info['revision']='mining_equipment_v3'
    return info
