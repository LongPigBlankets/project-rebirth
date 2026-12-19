"""Construction Equipment. The inventory composition adds the tower crane and breaker
to the same crawler dozer that stands on the ground as an oversize world unit.
"""
from math import pi, sin, cos
from mathutils import Matrix, Vector


def crawler_track(e, side):
    # Wrap individual track shoes round the idler and the final drive. Y is longitudinal.
    x = .775 * side
    front, rear, radius = -.94, .70, .385
    run = rear - front
    centre = .425
    face = .989 * side
    n = 12 if e.small else 32
    loop = [(y + .37*sin(a), centre + .37*cos(a))
            for y, start in ((rear, 0), (front, pi))
            for a in [start + pi*j/n for j in range(n+1)]]
    e.loft('track housing', [[(x+dx,y,z) for y,z in loop] for dx in (-.191,.191)], 'track', 1)
    count = 26 if e.small else 32
    step = (2*run + 2*pi*radius)/count
    for k in range(count):
        t = step*k
        if t < run:
            y,z,a = front+t, centre+radius, 0
        elif t < run+pi*radius:
            a = (t-run)/radius
            y,z = rear+radius*sin(a), centre+radius*cos(a)
        elif t < 2*run+pi*radius:
            y,z,a = rear-(t-run-pi*radius), centre-radius, pi
        else:
            a = pi+(t-2*run-pi*radius)/radius
            y,z = front+radius*sin(a), centre+radius*cos(a)
        frame = Matrix.Translation((x,y,z)) @ Matrix.Rotation(-a,4,'X')
        plate = e.block('track shoe',(0,0,0),(.434,.91*step,.08),'iron',1,0 if e.small else .013)
        plate.data.transform(frame)
        if not e.small:
            bar = e.block('grouser',(0,.022,.044),(.411,.028,.026),'rim',1,.005)
            bar.data.transform(frame)
    e.block('roller carrier',(face,-.117,.507),(.03,1.287,.215),'tyre',1,.014)
    e.rod((face,-.67,.639),(face,.396,.639),.033,'iron',1,10)
    e.block('inspection cover',(1.007*side,-.165,.534),(.026,.318,.163),'iron',1,.009)
    for y,rad in [(front,.303),(-.47,.165),(-.028,.165),(.326,.15),(rear,.318)]:
        z = centre if rad > .2 else rad+.065
        e.pin('roller',(face,y,z),rad,.041,'tyre',2,'X',n)
        e.pin('hub',(face+side*.021,y,z),rad*.79,.046,
              'ochre' if y==rear else 'iron',2,'X',n)
        e.pin('axle cap',(face+side*.047,y,z),rad*.30,.035,'track',1,'X',n)
        if y==rear:
            e.ring('drive ring',(face+side*.052,y,z),(1,0,0),.184,.207,.02,'bronze',2)
            e.pin('drive spindle',(face+side*.066,y,z),.074,.032,'sun',2,'X',n)
    # Push arms run from the chassis pivots out to the cheek plates.
    e.rod((1.08*side,.422,.365),(1.445*side,-1.42,.32),.09,'bronze',3,12)
    e.block('push beam',(1.092*side,-.24,.385),(.118,1.50,.195),'ochre',3,.037)
    for y in (-.831,.426):
        e.pin('pivot',(1.10*side,y,.385),.048,.159,'iron',2,'X',n)
        e.pin('pin head',(1.19*side,y,.385),.029,.018,'sun',2,'X',n)


def crawler_blade(e):
    # Rolled steel mouldboard in a yellow frame. The cutting edge leads the lip.
    sections = [(.028,-1.745),(.19,-1.625),(.34,-1.548),(.52,-1.482),
                (.67,-1.462),(.798,-1.47),(.91,-1.502)]
    blade = e.loft('curved mouldboard', [[(x,y+d,z) for x,d in
            [(-1.48,0),(1.48,0),(1.48,.113),(-1.48,.113)]] for z,y in sections], 'scoop',4)
    # Worn lower steel catches the light. The rolled lip shades the upper plate.
    for tone in ('wear','shade'):
        blade.data.materials.append(e.mat(tone))
    for face in blade.data.polygons:
        if face.normal.y < -.5:
            face.material_index = 1 if face.center.z < .34 else 2 if face.center.z > .64 else 0
    for s in (-1,1):
        cheek = [(1.476*s,y-.012,z) for z,y in sections]+[(1.476*s,-1.355,.918),
                  (1.476*s,-1.266,.781),(1.476*s,-1.285,.157),(1.476*s,-1.533,.028)]
        fleet_panel(e,'blade cheek',cheek,(s*.113,0,0),'ochre',3)
        e.pipe('edge rail',[(1.538*s,y,z) for z,y in sections],.053,'sun',3)
    if not e.small:
        # Scuffs on the lower curve follow the steel instead of floating in front.
        for j in range(29):
            x = -1.389 + j*.096
            t = .2+.68*(.5+.5*sin(71*j))
            a = (x,-1.632,.19)
            b = (x+.036*t,-1.632+.077*t,.19+.15*t)
            e.rod(a,b,.004,'rim',4,6)
    e.block('top rail',(0,-1.47,.916),(3.09,.152,.139),'ochre',3,.026)
    e.block('lip highlight',(0,-1.546,.963),(3.04,.014,.024),'glint',3)
    edge = [(x,y,z) for x,y,z in [(-1.53,-1.793,.014),(1.53,-1.793,.014),
                                 (1.53,-1.662,.19),(-1.53,-1.662,.19)]]
    fleet_panel(e,'wear strip',edge,(0,.086,0),'rim',5)
    for x in (-1.24,-.417,.417,1.24):
        e.rod((x,-1.72,.108),(x,-1.771,.144),.033,'track',5,10)
        e.rod((x,-1.76,.137),(x,-1.779,.15),.021,'glint',5,10)


def crawler_body(e):
    e.block('chassis',(0,-.08,.75),(1.35,2.195,.445),'track',1,.092,True)
    e.block('deck',(0,-.046,.971),(1.521,2.166,.202),'ochre',3,.064)
    e.block('rear cowl',(0,.826,1.103),(1.486,.496,.419),'ochre',3,.102)
    e.block('rear grille',(0,1.076,1.108),(.975,.038,.247),'track',1,.017)
    for z in (1.05,1.116,1.182):
        e.block('cooling louvre',(0,1.099,z),(.92,.022,.021),'iron',1)
    for s in (-1,1):
        e.block('rear lamp',(.584*s,1.074,1.143),(.127,.049,.088),'oxblood',6,.017)
    # Tapered radiator shell, with a raked grille, access doors and exhaust.
    e.loft('engine hood', [[(x,y,z) for x,y in [(-w,f),(w,f),(w,b),(-w,b)]]
          for z,w,f,b in [(.89,.638,-1.27,-.21),(1.284,.632,-1.19,-.238),
                          (1.367,.606,-1.159,-.251),(1.398,.55,-1.104,-.295)]], 'ochre',3)
    for i in range(4):
        e.block('radiator vane',(0,-1.26+i*.018,1.014+.081*i),(.897,.055,.046),'track',6,.009)
    for s in (-1,1):
        e.rod((.48*s,-1.115,.681),(.797*s,-1.393,.495),.095,'iron',2,12)
        e.rod((.48*s,-1.115,.681),(.684*s,-1.296,.56),.122,'ochre',3,12)
        e.block('engine access door',(s*.633,-.727,1.158),(.04,.761,.331),'sun',3,.018)
        for y in (-1.025,-.43):
            for z in (1.052,1.269):
                e.pin('door latch',(.666*s,y,z),.022,.034,'track',6,'X',8)
        e.block('mudguard',(.761*s,-.057,.936),(.43,2.077,.095),'bronze',3,.037)
        e.block('deck edge',(.969*s,-.057,.96),(.029,2.017,.026),'sun',3,.009)
    e.pin('exhaust',(-.294,-.677,1.486),.058,.23,'iron',6)
    e.pin('rain cap',(-.294,-.677,1.595),.102,.042,'rim',6)
    # Separate panels on the angled glass leave space for roof posts and seals.
    for name,z,w,front,rear,h,paint,label in (
            ('cab sill',1.135,.619,-.406,.723,.197,'iron',6),
            ('cab roof',2.011,.572,-.293,.698,.129,'ochre',3)):
        e.block(name,(0,(front+rear)/2,z),(w*2,rear-front,h),paint,label,.046)
    e.loft('glazed cab', [[(x,y,z) for x,y in [(-w,f),(w,f),(w,b),(-w,b)]]
           for z,w,f,b in [(1.197,.567,-.397,.681),(1.978,.508,-.242,.63)]],'window',7)
    for s in (-1,1):
        for bottom,top in [(-.395,-.24),(.67,.63),(-.204,-.114)]:
            e.rod((s*.57,bottom,1.18),(s*.513,top,1.983),.042,'track',6,10)
        e.rod((s*.571,-.388,1.198),(s*.571,.686,1.198),.033,'track',6,10)
        if not e.small:
            e.block('door pull',(.581*s,.42,1.16),(.036,.145,.026),'track',6)
    if not e.small:
        # Cream diagonal reflections lie on the windscreen and driver's side window.
        def wind(x,t):
            return (x,-.403+.155*t,1.197+.781*t)
        def side(y,t):
            return (.574-.059*t,y,1.197+.781*t)
        for x,w in [(-.48,.084),(-.19,.255)]:
            fleet_panel(e,'windscreen glint',[wind(x,.04),wind(x+w,.04),
                        wind(x+w+.305,.953),wind(x+.305,.953)],(0,.022,0),'reflection',7)
        fleet_panel(e,'side glint',[side(-.126,.085),side(.012,.085),side(.462,.952),
                    side(.324,.952)],(-.018,0,0),'reflection',7)
        fleet_panel(e,'seat silhouette',[side(.054,.0),side(.468,.0),side(.445,.44),
                    side(.38,.497),side(.279,.495)],(-.026,0,0),'track',7)


def crawler_fittings(e):
    # Near-view details on the parked dozer. Keep the poster's larger colour shapes intact.
    for s in (-1,1):
        e.rod((s*.555,.383,1.208),(s*.513,.39,1.97),.019,'track',6,8)
        e.block('cab lamp',(s*.437,-.309,1.984),(.183,.084,.092),'track',6,.013)
        e.block('lens',(s*.437,-.358,1.985),(.134,.024,.062),'glint',6,.009)
        e.block('door lock',(.602*s,.30,1.168),(.049,.181,.038),'track',6,.009)
        e.block('step tread',(.778*s,.146,1.062),(.306,.594,.037),'iron',6,.008)
        for j in range(6):
            e.block('step rib',(.781*s,-.083+.093*j,1.086),(.274,.036,.016),'track',6)
        e.pipe('grab rail',[(s*.68,-.267,1.066),(s*.801,-.267,1.112),
                (s*.801,-.267,1.42),(s*.775,-.267,1.47),(s*.569,-.267,1.47)],.021,'sun',3)
        for j in range(4):
            e.block('side vent',(.656*s,-.858+.073*j,1.154),(.019,.037,.165),'track',6,.008)
        e.block('warning lamp',(.646*s,-1.045,1.184),(.054,.092,.077),'vermilion',6,.017)
        e.block('stop light',(.47*s,.69,2.012),(.112,.048,.056),'oxblood',6)
    e.rod((0,.686,1.22),(0,.63,1.969),.016,'track',6,8)
    e.rod((0,-.417,1.212),(.226,-.334,1.652),.014,'track',6,8)
    e.rod((-.047,-.364,1.512),(.46,-.319,1.74),.021,'track',6,8)
    e.block('air intake',(0,.796,1.334),(.408,.227,.089),'iron',6,.018)
    for i in range(4):
        e.block('intake slot',(-.131+i*.088,.796,1.378),(.052,.174,.014),'track',6)
    for y in (-.124,.068,.26,.452):
        e.block('roof rib',(0,y,2.079),(.872,.04,.022),'sun',3,.008)


def construction_crane(e):
    # Flat to the inventory camera, behind the dozer. Leave a clear hook opening.
    x,y = -.79,6.85
    def beam(a,b,r=.045,tone='ochre',label=8):
        e.rod((a[0],y,a[1]),(b[0],y,b[1]),r,tone,label,12)
    def box(name,u,z,w,h,tone='ochre',label=8,depth=.225):
        e.block(name,(u,y,z),(w,depth,h),tone,label,.014)
    box('plinth',x,.062,1.33,.124,'iron',9,.46)
    for j in range(3):
        box('tower foundation',x,.23+j*.234,1.27-.287*j,.265,'bronze')
    box('mast shoe',x,.913,.524,.235)
    for sign in (-1,1):
        box('mast chord',x+.135*sign,1.95,.077,2.94)
    for k in range(8):
        dx = .135*(-1)**k
        beam((x-dx,.97+.243*k),(x+dx,.97+.243*(k+1)),.035,'sun')
    box('slewing deck',x,2.991,.431,.147,'iron',9)
    # Horizontal truss with alternating lattice diagonals and a tapered tip.
    for z,right in [(2.964,1.405),(3.296,1.026)]:
        box('jib chord',(right+x)/2,z,right-x+.084,.074)
    for k in range(6):
        a,b = (2.964,3.296) if k%2==0 else (3.296,2.964)
        beam((x+.365*k,a),(x+.365*(k+1),b),.039,'sun')
    box('counterjib',-1.264,3.109,1.063,.218)
    for z in (2.977,3.169):
        box('counterweight',-1.617,z,.61,.189,'iron',9,.325)
    box('upper ballast',-1.614,3.315,.451,.117,'sun')
    box('slewing head',x,3.129,.413,.414,'sun',8,.324)
    e.pin('slewing pin',(x,y-.171,3.121),.065,.034,'bronze',9,'Y')
    peak=(x+.049,3.861)
    for sx in (x-.111,x+.162):
        beam((sx,3.264),peak,.042)
    beam((x-.045,3.487),(x+.106,3.721),.025,'sun')
    for end in ((-1.55,3.376),(.469,3.318)):
        beam(peak,end,.016,'track',9)
    e.oval((peak[0],y,peak[1]),(.136,.116,.079),'sun',8)
    u=.718
    beam((u,2.966),(u,2.391),.026,'iron',9)
    e.pin('sheave',(u,y,2.427),.108,.114,'ochre',8,'Y')
    e.pin('hook axle',(u,y-.068,2.427),.043,.037,'rim',9,'Y')
    e.pipe('forged hook',[(u,y,2.339),(u,y,2.252),(u-.046,y,2.203)]+[
           (u+.10*cos(pi*.805+j*.394),y,2.108+.10*sin(pi*.805+j*.394))
           for j in range(11)],.037,'iron',9)


def construction_breaker(e):
    before=set(e.k.col.objects)
    # Point, chuck, exposed shaft and cast red gearbox. Breaker leans in from the left.
    e.spin((0,0),[(0,0),(.047,.315),(.049,.84),(0,.86)],'rim',10)
    e.pin('chuck',(0,0,.934),.117,.204,'iron',10)
    e.pin('chuck band',(0,0,1.032),.116,.05,'rim',10)
    e.pin('barrel',(0,0,1.26),.104,.448,'vermilion',11)
    for z in (1.431,1.486):
        e.pin('collar',(0,0,z),.145,.049,'oxblood',12)
    e.loft('hammer casting', [[(w*x,d*y,z) for x,y in
                [(-.76,-1),(.76,-1),(1,-.67),(1,.68),(.74,1),(-.74,1),(-1,.68),(-1,-.67)]]
           for z,w,d in [(1.488,.137,.128),(1.638,.169,.152),(1.722,.243,.191),
                         (2.181,.243,.191),(2.226,.328,.197),(2.429,.297,.18),
                         (2.486,.222,.155)]],'vermilion',11)
    e.block('gearbox seam',(0,-.194,2.201),(.49,.022,.041),'oxblood',11,.008)
    for z in (1.859,1.938,2.017):
        e.block('cooling slot',(0,-.197,z),(.229,.019,.034),'track',12,.009)
    e.pin('oil plug',(0,-.156,1.622),.047,.039,'rim',12,'Y')
    e.pin('crossbar',(0,0,2.213),.074,1.29,'iron',10,'X')
    for s in (-1,1):
        e.pin('grip',(s*.461,0,2.213),.096,.353,'tyre',10,'X')
        for x in (.327,.621):
            e.pin('grip lip',(s*x,0,2.213),.116,.048,'iron',10,'X')
    e.rod((-.143,-.193,1.789),(-.143,-.193,2.157),.012,'glint',11)
    e.rod((-.062,-.087,1.076),(-.062,-.087,1.384),.012,'glint',11)
    e.turn(set(e.k.col.objects)-before,(0,0,0),25)
    e.layout(before,(-2.032,-1.048,.015),.174,'Y')


def build_construction_equipment():
    e=MarketGoods('construction_equipment',3)
    for name,colours in {
        'ochre':'995718 e99924 ffc752', 'sun':'ba732a fab538 ffde76',
        'bronze':'714122 ad6d29 d99940', 'glint':'ffedb4',
        'track':'191e29 343437 504a44', 'tyre':'212633 494440 7a7063',
        'iron':'3a3939 6b6157 a89988', 'rim':'524c4a b29f85 e5cdaa',
        'wear':'645852 988474 b69f81', 'shade':'423c39 574b40 64594f',
        'scoop':'463e3b 746458 8a7561', 'window':'394456 788085 c7bba8',
        'reflection':'f8e2bd', 'vermilion':'772924 ce3926 fa6543',
        'oxblood':'571b20 952e24 d9542a'
    }.items():
        supply_paint(e,name,*colours.split())
    if e.small:
        supply_paint(e,'window','0b202f','304658','89a9be')
        crawler_fittings(e)
    crawler_body(e)
    for s in (-1,1):
        crawler_track(e,s)
    crawler_blade(e)
    if e.small:
        # The poster exaggerates blade width. Keep the parked unit 4.8 m long.
        for obj in e.k.col.objects:
            obj.data.transform(Matrix.Diagonal((.795,1.095,.97,1)))
    else:
        e.layout(set(),(.67,0,0),-1.027)
        construction_crane(e)
        construction_breaker(e)
    e.hosts = [obj.name for obj in e.k.col.objects if obj.name in {
        'chassis','curved mouldboard','glazed cab','track housing','hammer casting','mast chord','jib chord'}]
    info = goods_finish(e,'Tracked dozer with rolled blade, lattice tower crane and pneumatic breaker',[1,3,4,11])
    info['revision']='construction_equipment_v3'
    return info
