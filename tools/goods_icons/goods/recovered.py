"""Goods introduced in the recovery and fabrication review. Loaded by render.py."""
import math


def build_mixed_ore():
    e = MarketGoods('mixed_ore', 1)
    for key, hexcode in dict(ink='0c2035', stone='424f5d', edge='71808c', silver='b5b3a9',
                             shadow='253448', ore='d77923', ivory='fff0cf', oak='ffb446',
                             grain='9b4916').items():
        supply_paint(e, key, hexcode)

    # Front profiles in a 120-unit square. The unidentified rock never shows
    # a specific mineral. The tool and question mark are confined to the UI.
    def cut(name, path, y, tone, label, depth=.012):
        return fleet_panel(e, name, [((x-60)/60.5,y,(121-z)/60) for x,z in path],
                           (0,depth,0), tone, label)

    rim = [(3,90),(5,76),(12,71),(16,62),(24,57),(27,50),(42,40),(50,29),
           (56,24),(65,24),(74,20),(91,16),(97,21),(99,29),(106,34),(108,44),
           (114,50),(118,60),(113,71),(111,80),(119,93),(107,107),(94,112),
           (77,114),(66,110),(52,115),(40,111),(29,111),(17,99),(9,98)]
    rock = cut('ore matrix',rim,0,'stone',1,.47)
    e.hosts.append(rock.name)
    cut('ridge',rim[:14]+[(88,24),(71,30),(65,38),(57,35),(41,55),(30,59),(17,76)],-.01,'edge',1)
    cut('cleavage',[(46,41),(57,25),(74,21),(90,17),(84,24),(66,32),(60,30)],-.02,'silver',1)
    cut('skirt',rim[17:27]+[(51,101),(79,99),(105,77)],-.014,'shadow',1)
    cut('split',[(90,94),(113,61),(110,75),(105,78)],-.027,'edge',1)
    cut('oxide seam',[(10,74),(14,64),(29,53),(44,45),(56,39),(63,42),(69,32),
                      (84,26),(91,18),(96,23),(87,28),(74,32),(65,46),(55,45),(40,59),(35,57)],-.032,'ore',2)
    cut('low seam',[(29,94),(48,81),(56,83),(64,91),(75,94),(87,104),(88,109),
                    (76,101),(63,98),(53,90),(45,89)],-.035,'ore',2)
    for x,z,w in [(35,112,9),(52,110,13),(52,59,5),(24,76,6)]:
        cut('spall',[(x-w,z+6),(x-.3*w,z-3),(x+.3*w,z-5),(x+w,z+2),(x+.52*w,z+7)],-.045,'edge',3)
    def curve(a,b,c,n=22):
        return [tuple((1-t)**2*p+2*t*(1-t)*q+t*t*r for p,q,r in zip(a,b,c))
                for t in (i/n for i in range(n))]

    # Keep the socket, the end grain and both sides of the shaft on one axis.
    # The shaft runs through the forged head and emerges above the eye.
    def handle(z):
        return 40 - .258*(z-26)

    def shaft(name, path, y, tone, label=4, depth=.012):
        ob = cut(name,[(handle(z)+offset,z) for offset,z in path],y,tone,label,depth)
        e.hosts.append(ob.name)

    shaft('haft',[(-7,115),(-6,6),(-4,4),(2,3),(6,5),(7,117),
                  (4,119),(-3,119)],-.08,'oak',4,.10)
    shaft('heartwood',[(3,118),(3.5,9),(6,8),(7,117)],-.09,'grain')
    for x,z in [(-4,108),(.6,87),(-3,59),(2,68),(-1,111)]:
        shaft('grain',[(x,z),(x+.6,z-23),(x+1.3,z-10)],-.094,'grain')
    shaft('end grain',[(-7,115),(-5,113),(1,113),(6,115),(7,117),
                       (4,119),(-3,119)],-.098,'grain')
    crown = curve((4,47),(27,-10),(86,12))
    cut('forged pick',crown+curve((86,12),(37,10),(4,47)),-.12,'edge',5,.09)
    cut('bevel',crown+curve((86,12),(33,-2),(4,47)),-.13,'ivory',5)
    shaft('eye',[(-12,12),(-8,9),(6,6),(9,7),(12,21),(6,25),(-9,27)],
          -.15,'silver',5,.08)
    shaft('forged rim',[(-12,12),(-8,9),(6,6),(9,7),(6,9),(-8,12),(-11,15)],
          -.161,'ivory',5)
    shaft('socket',[(-9,24),(-4,21),(5,19),(10,20),(9,31),(6,33),
                    (0,31),(-5,31),(-9,32)],-.17,'ink',5,.11)
    shaft('steel band',[(-8,26),(-3,23),(4,22),(8,23),(8,29),(3,28),
                        (-4,28),(-8,30)],-.18,'edge',5)
    shaft('socket glint',[(-8,26),(-3,23),(3,22),(-1,24),(-4,28),(-8,30)],
          -.19,'ivory',5)
    for x,z in [(64,29),(74,26),(47,59),(101,48),(92,88),(32,80),(104,84)]:
        cut('chisel mark',[(x,z),(x+2,z-3),(x+6,z-5),(x+3,z-1)],-.055,'shadow',1)
    cut('bright chip',[(46,110),(55,105),(61,110),(55,109)],-.064,'silver',3)

    def hook(expand):
        arc = [(82+(18+expand)*math.cos(a),54+(16+expand)*math.sin(a))
               for a in (math.pi+4.15*i/48 for i in range(49))]
        inside = [(82+(6-expand)*math.cos(a),54+(6-expand)*math.sin(a))
                  for a in (math.pi+4.15*i/48 for i in reversed(range(49)))]
        return arc+[(84+expand,72),(84+expand,76+expand),(72-expand,76+expand),
                    (73-expand,67),(79-expand,61)]+inside
    for a,y,tone in [(2.6,-.17,'ink'),(0,-.185,'ivory')]:
        cut('unknown',hook(a),y,tone,6)
        cut('point',[(72-a,80-a),(84+a,80-a),(84+a,92+a),(72-a,92+a)],y,tone,6)
    info = supply_detail(e,'Banded ore, forged pick with a fitted collar and a cream question mark',[1,5])
    info['revision'] = 'mixed_ore_v3'
    return info


def build_carbon_fibre():
    e = MarketGoods('carbon_fibre', 35, -45)
    cargo = e.small
    for key,tone in dict(tow='171d26', weft='818c97', graphite='2c3540', kraft='e9ae62',
                         bore='603820', binding='ad702f', buckle='b8bec1').items():
        supply_paint(e,key,tone)
    r = .16 if cargo else .43
    length = 1.04
    z0 = r+(.004 if cargo else .019)
    n,rows = (32,18) if cargo else (56,24)

    def tube(name,start,end,inside,outside,tone,label,pattern=False):
        # A real hollow winding. The outer cylinder shares vertices across
        # the two-over, two-under pattern so the weave follows its curvature.
        steps=rows if pattern else 1
        profile=[(start,inside)]+[(start+(end-start)*j/steps,outside)
                                  for j in range(steps+1)]+[(end,inside)]
        verts=[(x,radius*math.cos(i*math.tau/n),z0+radius*math.sin(i*math.tau/n))
               for x,radius in profile for i in range(n)]
        faces=[]
        for j in range(len(profile)):
            for i in range(n):
                a=j*n; b=((j+1)%len(profile))*n
                v=(i+1)%n
                faces.append((a+i,a+v,b+v,b+i))
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(verts,[],faces)
        ob=e.part(e.k.obj(name,mesh,e.mat(tone)),label,pattern)
        if pattern:
            mesh.materials.append(e.mat('weft'))
            for f in mesh.polygons:
                j,i=divmod(f.index,n)
                f.material_index=int(1<=j<=steps and (i+j)%4<2)
        if name=='core':
            mesh.materials.append(e.mat('bore'))
            for f in mesh.polygons:
                if f.index>=3*n:f.material_index=1

    tube('twill',-length/2,length/2,r*.445,r,'tow',1,True)
    tube('core',-.522,.522,r*.343,r*.447,'kraft',2)
    if cargo:
        for x in [-.34,.34]:
            tube('strap',x-.021,x+.021,r-.002,r+.004,'binding',3)
            e.block('buckle',(x,0,z0+r+.005),(.05,.057,.009),'buckle',4,.002)
    else:
        # Dark interior and concentric winding ends.
        e.pin('core shade',(.32,0,z0),.344*r,.012,'bore',2,'X',48)
        for i in range(5):
            d=r*(.52+.101*i)
            tube('winding',-.522,-.519,d,d+.009,'weft',1)
        loops=[]
        for j in range(rows+1):
            x=length*(j/rows-.5)
            edge=[]
            for k in range(17):
                t=k/16
                y=.04-.706*t+.183*x*t**2
                edge.append((x,y,.018+.025*t*t*(1+math.sin(x*6))+.012*t**4))
            loops.append(edge+[(u,v,z-.014) for u,v,z in reversed(edge)])
        sheet=e.loft('unrolled cloth',loops,'tow',5)
        sheet.data.materials.append(e.mat('weft'))
        for face in sheet.data.polygons:
            j,k=divmod(face.index-2,len(loops[0]))
            if j>=0 and k<16: face.material_index=int((j+k)%4<2)
    return supply_detail(e,'Graphite twill rolled on a cardboard tube with a visible bore',[1,2])


def build_window():
    e=MarketGoods('window', 5, -18)
    cargo=e.small
    # The 80 mm rack spacing includes the folded catch. Both faces receive
    # stops, seals and a reflected stripe so they read on either side of the rack.
    h=1.10 if cargo else 1.15
    for key,palette in dict(enamel='ab9575 ead6ac ffebc3',seal='112739 152739 173145',
                            glass='437c8c 509ea5 53a4ad',brass='985d19 c78b24 f0b83e',
                            gleam='a5c4bf c8e6e1 fff2d3').items():
        supply_paint(e,key,*palette.split())
    def bar(name,x,y,z,w,d,t,tone,label,host=False):
        return e.block(name,(x,y,z),(w,d,t),tone,label,
                       0 if cargo else min(.004,.14*min(w,d,t)),host)
    for side in (-1,1):
        bar('jamb',side*.563,0,h/2,.074,.064,h,'enamel',1,True)
        bar('rail',0,0,h/2+side*(h/2-.037),1.052,.064,.074,'enamel',1)
    bar('stile',0,0,h/2,.074,.062,h-.148,'enamel',2)
    for hand in (-1,1):
        x=.2815*hand
        tag=3 if hand<0 else 4
        bar('seal',x,0,h/2,.489,.046,h-.148,'seal',tag)
        bar('glass',x,0,h/2,.381,.049,h-.272,'glass',5)
        for side in (-1,1):
            bar('sash',x+side*.218,0,h/2,.036,.055,h-.17,'enamel',tag)
            bar('bead',x,0,h/2+side*(h/2-.106),.40,.055,.042,'enamel',tag)
            bar('hinge',hand*.523,-.029,h/2+side*(h/2-.236),.027,.012,.091,'enamel',6)
            for offset,w in [(0,.071),(-.108,.034)]:
                path=[(-.19,h-.505-offset),(.126+offset,h-.137),
                      (.126+offset-w,h-.137),(-.19,h-.505-offset+w*1.165)]
                fleet_panel(e,'reflection',[(x+u,side*.025,v) for u,v in path],
                            (0,-side*.001,0),'gleam',7)
    bar('escutcheon',0,-.032,h/2,.047,.004,.168,'brass',8)
    depth=.004 if cargo else .023
    bar('catch',.061,-.034-depth/2,h/2,.143,depth,.031,'brass',9)
    for sign in (-1,1):
        e.pin('screw',(0,-.034,h/2+sign*.061),.007,.002,'seal',8,'Y',10)
    return supply_detail(e,'Two glazed casements with recessed beads, brass latch and a pair of reflected stripes',[1])


def ore_relief(good, palette):
    """Build layered, closed relief meshes on the inventory camera plane."""
    e = MarketGoods(good, 1)
    for key, colour in palette.items():
        supply_paint(e, key, colour)

    def panel(name, path, layer, tone, label):
        points = [((x-60)/60, -layer*.015, (120-z)/60) for x,z in path]
        ob = fleet_panel(e, name, points, (0,.018,0), tone, label)
        e.hosts.append(ob.name)
        return ob
    return e, panel


def build_molybdenum_ore():
    e, cut = ore_relief('molybdenum_ore', dict(
        quartz='d0a26d', cream='ffe9bd', tan='ac7951', ink='142238',
        flank='1b3145', steel='386584', ice='c1e1f3', blue='6598b5', edge='80b5d2'))
    cut('quartz',[(4,98),(9,83),(23,58),(92,43),(110,63),(115,93),(109,111),
                  (96,117),(88,116),(81,119),(31,118),(24,114),(13,113),(10,104)],0,'quartz',1)
    cut('quartz ridge',[(7,92),(31,63),(100,53),(109,64),(73,103),(63,98),
                        (53,111),(34,117),(43,104),(14,111),(20,102)],1,'cream',1)
    cut('ochre',[(15,113),(31,109),(43,104),(33,117),(25,114)],2,'tan',1)
    cut('chip',[(55,117),(63,99),(69,105),(80,112),(71,110),(62,118)],2,'cream',1)
    cut('chip',[(88,115),(95,102),(106,107),(96,117)],2,'cream',1)

    def tablet(points, layer, label, thickness):
        a,b,c,d,f,g = points
        def down(p,t):
            return (p[0]+(.5 if p==a else -.7)*t,p[1]+t*thickness)
        rim = [g,f,d]
        cut('lamellar crystal',[a,b,c,d]+[down(p,1) for p in reversed(rim)]+[down(a,1)],
            layer,'ink',label)
        cut('cleavage',rim+[down(p,.85) for p in reversed(rim)],layer+1,'flank',label)
        for t in (.28,.54):
            cut('silver edge',[down(p,t) for p in rim]+[down(p,t+.075) for p in reversed(rim)],
                layer+2,'edge',label)
        cut('hexagonal face',points,layer+3,'steel',label)

    tablet([(12,39),(41,3),(86,2),(109,30),(89,56),(29,66)],3,2,17)
    cut('upper rim',[(31,17),(42,4),(64,3),(51,12)],7,'edge',2)
    cut('sky',[(33,17),(43,5),(49,5),(40,13)],8,'blue',2)
    cut('highlight',[(23,53),(79,2.4),(86,2),(93,10),(42,58)],7,'ice',2)
    cut('reflection',[(61,39),(93,10),(100,21)],8,'blue',2)
    cut('edge',[(61,60),(91,50),(107,32),(89,56)],8,'blue',2)
    tablet([(2,72),(16,53),(48,48),(67,67),(54,88),(21,93)],9,3,12)
    cut('sky',[(10,61),(17,54),(34,51)],13,'blue',3)
    cut('sheen',[(18,89),(43,49),(48,48),(54,54),(28,92),(21,93)],13,'ice',3)
    cut('reflection',[(37,78),(54,54),(61,61)],14,'blue',3)
    cut('edge',[(44,89),(57,82),(64,72),(54,88)],14,'edge',3)
    tablet([(61,85),(74,69),(100,65),(118,82),(106,99),(76,103)],15,4,11)
    cut('sky',[(65,81),(75,70),(94,66)],19,'blue',4)
    cut('highlight',[(72,98),(94,66),(100,65),(105,70),(79,102),(76,103)],19,'ice',4)
    cut('reflection',[(88,91),(105,70),(111,76)],20,'blue',4)
    cut('edge',[(94,100),(107,94),(114,86),(106,99)],20,'edge',4)
    return supply_detail(e,'Three layered molybdenite plates on pale quartz',[2,3,4])


def build_platinum_group_ore():
    e, cut = ore_relief('platinum_group_ore', dict(
        basalt='202b43', shade='101d34', rock='383b4a', top='525362', ochre='be8935',
        white='fff8e7', vein='f0e8d6', sage='839789', shadow='9c9288', silver='d4cbbc'))
    cut('chromitite',[(2,60),(11,35),(11,31),(15,25),(41,12),(46,3),(58,2),
                      (68,7),(75,7),(85,10),(101,9),(106,12),(111,17),(110,27),
                      (118,39),(112,58),(109,62),(107,76),(100,83),(92,98),
                      (54,114),(48,114),(27,119),(22,115),(7,110),(4,102),
                      (6,94),(5,86),(8,77),(6,70),(2,65)],0,'basalt',1)
    cut('cleft',[(3,62),(28,46),(34,28),(57,17),(82,10),(103,12),(98,27),
                  (83,43),(115,40),(95,68),(85,91),(65,103),(47,113),
                  (27,118),(8,109)],1,'shade',1)
    cut('crown',[(16,25),(39,14),(48,16),(44,21),(55,18),(35,28)],2,'top',2)
    cut('crown',[(41,13),(46,4),(57,3),(67,8),(76,8),(49,19),(51,14)],2,'top',2)
    cut('ridge',[(5,61),(21,47),(30,42),(43,29),(50,26),(65,15),(78,10),(85,11),
                 (101,10),(105,13),(95,19),(80,23),(78,18),(68,19),(76,21),
                 (70,35),(61,34),(42,44),(41,49),(33,54),(28,52),(20,58),
                 (22,55)],2,'top',2)
    cut('shale',[(6,89),(14,66),(21,55),(27,53),(34,61),(44,45),(61,36),
                 (71,38),(74,46),(42,69),(24,82),(17,83),(12,88),(14,72)],2,'rock',3)
    cut('cleavage',[(71,45),(80,26),(96,21),(85,31),(81,40)],2,'rock',3)
    cut('cleavage',[(84,54),(95,42),(102,32),(108,40),(114,41),(100,46),
                    (94,54),(103,49),(93,58)],2,'rock',3)
    cut('cleavage',[(22,107),(34,84),(45,75),(63,62),(73,56),(81,54),
                    (93,58),(88,71),(72,76),(78,64),(70,73),(65,76),(52,76),
                    (47,91),(36,96),(37,92)],2,'rock',3)
    cut('lower edge',[(18,111),(28,106),(37,97),(48,92),(53,78),(64,78),(54,96),
                      (36,105),(28,116),(24,112)],2,'top',2)
    cut('wedge',[(92,76),(101,55),(114,44),(107,61),(105,75),(96,80)],2,'rock',3)
    cut('split',[(34,49),(45,34),(49,33)],3,'shade',3)
    cut('matrix',[(6,102),(7,96),(11,93),(12,89),(16,84),(25,80),(27,74),(34,68),
                  (40,70),(45,65),(49,57),(55,51),(57,45),(62,41),(67,43),(72,42),
                  (69,46),(77,43),(82,40),(84,32),(96,26),(99,26),(100,20),(104,13),
                  (109,17),(109,23),(105,25),(103,30),(99,33),(92,43),(87,44),(83,51),
                  (73,53),(70,50),(65,58),(56,68),(49,71),(45,76),(39,77),(35,83),
                  (30,85),(23,91),(19,93),(16,98),(10,102),(7,107)],4,'vein',4)
    cut('olivine',[(98,30),(104,20),(105,14),(108,17),(104,24)],5,'sage',4)
    cut('olivine',[(43,73),(47,65),(53,61),(52,66)],5,'sage',4)
    cut('olivine',[(9,100),(11,96),(16,92),(13,98)],5,'sage',4)
    cut('sulfide',[(88,29),(93,23),(97,22),(97,25)],5,'ochre',4)
    cut('sulfide',[(23,90),(26,85),(30,84),(26,90)],5,'ochre',4)
    cut('sulfide',[(39,68),(43,63),(46,61),(42,68)],5,'ochre',4)
    cut('spall',[(70,113),(73,103),(82,92),(92,87),(106,88),(112,93),
                 (112,99),(109,108),(91,118),(76,117)],6,'basalt',6)
    cut('spall face',[(74,110),(80,97),(89,91),(105,89),(108,92),(92,108),
                      (85,109),(81,114),(76,114)],7,'top',6)
    cut('spall vein',[(72,113),(77,108),(88,104),(95,99),(102,94),(109,92),
                      (110,96),(101,100),(98,106),(91,107),(79,113)],8,'vein',4)

    def nodule(x,z,w,label):
        def plane(points,layer,tone):
            cut('platinum',[(x+i*w,z+j*w) for i,j in points],layer,tone,label)
        plane([(-1,.29),(-.54,-.28),(-.38,-.68),(.1,-1),(1,-.48),(.82,.33),
               (.33,.59),(-.68,1),(-.97,.78)],9,'silver')
        plane([(-1,.29),(-.54,-.28),(-.38,-.68),(.1,-1),(.63,-.71),
               (.05,-.43),(-.15,-.05),(.31,.11),(-.42,.55)],10,'white')
        plane([(-.14,-.06),(.09,-.48),(.69,-.69),(.36,-.26)],11,'shadow')
        plane([(-.88,.37),(-.23,.32),(-.44,.72),(-.69,.91)],11,'shadow')
    for i,(x,z,w) in enumerate([(62,55,9.6),(35,77,6),(90,35,4.9),(79,47,3.4),
                                 (19,88,3.2),(95,101,3.7)]):
        nodule(x,z,w,7+i)
    return supply_detail(e,'Fractured chromitite with a pale platinum-bearing vein and broken spall',[1,6])
